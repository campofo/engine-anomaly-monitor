# Telemetry Payload Schema

This is the contract between the ESP32 edge firmware (`firmware/`) and the
processing backend (Phase 2). The firmware publishes one **window** of vibration
samples plus a single temperature reading per MQTT message.

## Topics

| Topic | Direction | Payload |
| --- | --- | --- |
| `engine/<device_id>/telemetry` | ESP32 → backend | telemetry window (below) |
| `engine/<device_id>/status` | ESP32 → backend | `"online"` / `"offline"` (retained; `offline` is the MQTT Last-Will) |

## Telemetry message

```json
{
  "device_id": "esp32-engine-01",
  "ts_ms": 1730000000000,
  "sample_rate_hz": 50,
  "n": 128,
  "accel": {
    "x": [0.01, -0.02, ...],
    "y": [0.00,  0.01, ...],
    "z": [1.00,  0.99, ...]
  },
  "temperature_c": 78.5,
  "engine_state": "idle",
  "test_condition": "normal"
}
```

### Fields

| Field | Type | Notes |
| --- | --- | --- |
| `device_id` | string | Stable per-device identifier. |
| `ts_ms` | integer | Epoch milliseconds at the **start** of the window. |
| `sample_rate_hz` | integer | Vibration sampling rate (default 50 Hz). |
| `n` | integer | Number of samples per axis in this window (default 128). |
| `accel.x/y/z` | array[float] | Acceleration in **g**, length `n`, sampled in parallel. |
| `temperature_c` | float or null | One DS18B20 reading per window; `null` if the sensor read failed. |
| `engine_state` | string | `idle` \| `rev` \| `off` — operating context. |
| `test_condition` | string | Free-form label for the test run (e.g. `normal`, `loose-mount`). |

### Notes for the backend
- A window of `n` samples at `sample_rate_hz` covers `n / sample_rate_hz`
  seconds (default 128 / 50 = 2.56 s) — the unit for FFT / RMS / kurtosis
  feature extraction in Phase 2.
- Arrays `accel.x`, `accel.y`, `accel.z` are index-aligned (sample `i` across the
  three axes shares one instant).
