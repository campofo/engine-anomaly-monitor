"""Vibration + temperature acquisition loop.

Samples the accelerometer at a fixed rate into fixed-size windows, reads the
(slow) temperature sensor once per window, assembles a telemetry payload matching
``docs/payload-schema.md``, and publishes it over MQTT.
"""

import time


def _epoch_ms():
    # time.time() is epoch seconds (int on MicroPython once the RTC is set via
    # NTP; real wall-clock on CPython for the simulator).
    return int(time.time() * 1000)


class Acquisition:
    def __init__(self, accel, temp, publisher, config):
        self._accel = accel          # MPU6050 (or mock) with .read_accel()
        self._temp = temp            # DS18B20 (or mock) with start_conversion()/read()
        self._publisher = publisher  # MqttPublisher
        self._cfg = config

        self._rate = config.SAMPLE_RATE_HZ
        self._window = config.WINDOW_SIZE
        self._period_ms = max(1, 1000 // self._rate)
        self._telemetry_topic = "engine/%s/telemetry" % config.DEVICE_ID

    def _sample_window(self):
        """Collect one window of samples. Returns (ts_ms, xs, ys, zs, temp_c)."""
        xs = [0.0] * self._window
        ys = [0.0] * self._window
        zs = [0.0] * self._window

        # Kick off the slow temperature conversion; it completes in the
        # background while we sample vibration (window >> 750 ms).
        self._temp.start_conversion()

        ts_ms = _epoch_ms()
        next_tick = time.ticks_ms()
        for i in range(self._window):
            ax, ay, az = self._accel.read_accel()
            xs[i] = ax
            ys[i] = ay
            zs[i] = az
            next_tick = time.ticks_add(next_tick, self._period_ms)
            delay = time.ticks_diff(next_tick, time.ticks_ms())
            if delay > 0:
                time.sleep_ms(delay)

        temp_c = self._temp.read()
        return ts_ms, xs, ys, zs, temp_c

    def _build_payload(self, ts_ms, xs, ys, zs, temp_c):
        return {
            "device_id": self._cfg.DEVICE_ID,
            "ts_ms": ts_ms,
            "sample_rate_hz": self._rate,
            "n": self._window,
            "accel": {"x": xs, "y": ys, "z": zs},
            "temperature_c": temp_c,
            "engine_state": self._cfg.ENGINE_STATE,
            "test_condition": self._cfg.TEST_CONDITION,
        }

    def run_once(self):
        """Acquire one window and publish it. Returns the payload."""
        ts_ms, xs, ys, zs, temp_c = self._sample_window()
        payload = self._build_payload(ts_ms, xs, ys, zs, temp_c)
        self._publisher.publish_json(self._telemetry_topic, payload)
        return payload

    def run_forever(self, max_windows=None):
        """Continuously acquire and publish windows.

        ``max_windows`` bounds the loop (used by the simulator/tests); ``None``
        runs indefinitely on the device.
        """
        count = 0
        while max_windows is None or count < max_windows:
            self.run_once()
            count += 1
