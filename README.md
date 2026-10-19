# IoT Engine Anomaly Monitoring

An IoT-based intelligent monitoring system for **early anomaly detection in petrol
car engines** (GCTU project proposal, Augustus Ofosu Amoa). An ESP32 edge device
reads engine **vibration** (MPU6050 accelerometer) and **temperature** (DS18B20),
streams it over Wi-Fi/MQTT to a backend that extracts signal features and runs
unsupervised anomaly detection, and raises alerts on a dashboard.

## Status

| Phase | Component | State |
| --- | --- | --- |
| 1 | **ESP32 edge firmware (MicroPython)** | ✅ implemented (`firmware/`) |
| 1 | Desktop simulator (no hardware needed) | ✅ implemented (`sim/`) |
| 2 | Signal processing / feature extraction | ✅ implemented (`backend/`) |
| 3 | Anomaly detection (Isolation Forest) | ✅ implemented (`ml/`) |
| 4 | Dashboard & alerts (Streamlit) | ✅ implemented (`dashboard/`) |

## Repo layout

```
firmware/   MicroPython firmware for the ESP32 (drivers, Wi-Fi, MQTT, acquisition)
sim/        Desktop CPython harness that runs the firmware against mock sensors
backend/    Phase 2 — feature extraction (stub)
ml/         Phase 3 — anomaly detection (stub)
dashboard/  Phase 4 — dashboard & alerts (stub)
docs/       payload-schema.md — the firmware↔backend message contract
```

## Try it now (no hardware)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-sim.txt
python3 sim/run_sim.py
```

This runs the real firmware modules against synthetic `normal` and `abnormal`
engine signals, prints the published MQTT telemetry, and validates every message
against [`docs/payload-schema.md`](docs/payload-schema.md).

## Deploy to a real ESP32

1. Flash MicroPython to the board (see <https://micropython.org/download/esp32/>).
2. `cp firmware/config.example.py firmware/config.py` and fill in Wi-Fi + MQTT
   details.
3. Install `umqtt.simple` on the device (`mip install umqtt.simple`).
4. Upload the `firmware/` contents (e.g. `mpremote cp -r firmware/. :`).
5. Run a broker (e.g. Mosquitto) and watch data arrive:
   `mosquitto_sub -t 'engine/#' -v`

### Wiring

| Sensor | Signal | ESP32 pin (default, see `config.py`) |
| --- | --- | --- |
| MPU6050 | SDA / SCL | GPIO21 / GPIO22 |
| DS18B20 | data (OneWire) | GPIO4 (with 4.7 kΩ pull-up to 3V3) |

_Scope note: sensors are externally mounted; the system does not modify the
vehicle ECU or any safety-critical component._
