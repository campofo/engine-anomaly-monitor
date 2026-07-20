"""Desktop simulator / smoke test for the ESP32 firmware.

Runs the *real* firmware modules (`acquisition`, `drivers.*`, `net.*`) against
mock MicroPython modules and synthetic engine signals — no hardware required.
For both a `normal` and an `abnormal` engine, it acquires a few telemetry
windows, validates each published message against the payload schema, and prints
a summary. Exits non-zero if any message is malformed.

Usage:
    python3 sim/run_sim.py [--windows N]
"""

import argparse
import math
import os
import sys
import time as _real_time
import types


# --- Wire up import paths and mock modules BEFORE importing the firmware ----
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIRMWARE = os.path.join(ROOT, "firmware")
MOCKS = os.path.join(HERE, "mocks")

# Firmware + mocks + sim on the path. Mocks first so `machine`, `network`,
# `onewire`, `ds18x20`, `umqtt` resolve to the fakes.
for path in (MOCKS, FIRMWARE, HERE):
    if path not in sys.path:
        sys.path.insert(0, path)


def _install_mock_time():
    """`time` is a builtin, so path-shadowing can't override it — inject a mock
    into sys.modules that adds MicroPython's tick/sleep_ms API and skips real
    sleeps so the sim runs fast."""
    mock = types.ModuleType("time")
    mock.time = _real_time.time
    mock.sleep = lambda seconds: None
    mock.sleep_ms = lambda ms: None
    mock.ticks_ms = lambda: int(_real_time.monotonic() * 1000)
    mock.ticks_add = lambda ticks, delta: ticks + delta
    mock.ticks_diff = lambda a, b: a - b
    sys.modules["time"] = mock


_install_mock_time()

# Inject the simulator config as the firmware's `config` module.
import sim_config  # noqa: E402
sys.modules["config"] = sim_config

import signalbus  # noqa: E402  (mock shared bus)
from fake_signals import EngineSignal  # noqa: E402
from umqtt import simple as mock_mqtt  # noqa: E402

# Firmware under test.
from drivers.mpu6050 import MPU6050  # noqa: E402
from drivers.ds18b20 import DS18B20  # noqa: E402
from net.mqtt import MqttPublisher  # noqa: E402
from acquisition import Acquisition  # noqa: E402


# --- Payload validation -----------------------------------------------------
SCHEMA = {
    "type": "object",
    "required": ["device_id", "ts_ms", "sample_rate_hz", "n", "accel",
                 "temperature_c", "engine_state", "test_condition"],
    "properties": {
        "device_id": {"type": "string"},
        "ts_ms": {"type": "integer"},
        "sample_rate_hz": {"type": "integer"},
        "n": {"type": "integer"},
        "accel": {
            "type": "object",
            "required": ["x", "y", "z"],
            "properties": {
                "x": {"type": "array", "items": {"type": "number"}},
                "y": {"type": "array", "items": {"type": "number"}},
                "z": {"type": "array", "items": {"type": "number"}},
            },
        },
        "temperature_c": {"type": ["number", "null"]},
        "engine_state": {"type": "string"},
        "test_condition": {"type": "string"},
    },
}


def validate(payload):
    """Validate against SCHEMA (jsonschema if available, else basic checks)."""
    try:
        import jsonschema
        jsonschema.validate(payload, SCHEMA)
    except ImportError:
        for key in SCHEMA["required"]:
            assert key in payload, "missing key: %s" % key
    # Cross-field checks jsonschema alone doesn't cover:
    n = payload["n"]
    for axis in ("x", "y", "z"):
        assert len(payload["accel"][axis]) == n, "axis %s length != n" % axis


def _rms(values):
    return math.sqrt(sum(v * v for v in values) / len(values))


def run_mode(mode, windows):
    import json

    signalbus.set_source(EngineSignal(mode=mode, sample_rate_hz=sim_config.SAMPLE_RATE_HZ, seed=42))
    sim_config.TEST_CONDITION = mode
    mock_mqtt.reset()

    # Build the firmware objects the same way main.build() does.
    from machine import Pin, I2C
    i2c = I2C(0, scl=Pin(sim_config.I2C_SCL_PIN), sda=Pin(sim_config.I2C_SDA_PIN),
              freq=sim_config.I2C_FREQ)
    accel = MPU6050(i2c, accel_range_g=sim_config.ACCEL_RANGE_G)
    temp = DS18B20(sim_config.DS18B20_PIN)
    publisher = MqttPublisher(
        client_id=sim_config.DEVICE_ID, host=sim_config.MQTT_HOST,
        port=sim_config.MQTT_PORT, status_topic="engine/%s/status" % sim_config.DEVICE_ID)
    publisher.connect()

    acq = Acquisition(accel, temp, publisher, sim_config)
    acq.run_forever(max_windows=windows)

    telemetry = [(t, r) for (t, r) in mock_mqtt.published if t.endswith("/telemetry")]
    status = [(t, r) for (t, r) in mock_mqtt.published if t.endswith("/status")]

    print("\n=== mode: %s (%d windows) ===" % (mode, windows))
    print("  status messages: %s" % ", ".join(r for _, r in status))
    assert len(telemetry) == windows, "expected %d telemetry messages, got %d" % (
        windows, len(telemetry))
    for topic, raw in telemetry:
        payload = json.loads(raw)
        validate(payload)
        rms_z = _rms(payload["accel"]["z"])
        rms_x = _rms(payload["accel"]["x"])
        print("  topic=%s  n=%d  temp=%.1fC  rms_x=%.3fg  rms_z=%.3fg  bytes=%d"
              % (topic, payload["n"], payload["temperature_c"], rms_x, rms_z, len(raw)))

    # Return a representative payload for cross-mode comparison.
    return json.loads(telemetry[0][1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--windows", type=int, default=2)
    args = parser.parse_args()

    normal = run_mode("normal", args.windows)
    abnormal = run_mode("abnormal", args.windows)

    # Sanity: abnormal run should be hotter and shakier than normal.
    n_rms = _rms(normal["accel"]["x"])
    a_rms = _rms(abnormal["accel"]["x"])
    print("\n=== comparison ===")
    print("  temperature: normal=%.1fC  abnormal=%.1fC" %
          (normal["temperature_c"], abnormal["temperature_c"]))
    print("  vibration rms_x: normal=%.3fg  abnormal=%.3fg" % (n_rms, a_rms))
    assert abnormal["temperature_c"] > normal["temperature_c"], "abnormal should be hotter"
    assert a_rms > n_rms, "abnormal should vibrate more"

    print("\nOK: all telemetry validated against the payload schema.")


if __name__ == "__main__":
    main()
