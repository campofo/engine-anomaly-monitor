# Backend — Processing & Feature Extraction (Phase 2)

Consumes telemetry windows (`engine/+/telemetry`, see
[`../docs/payload-schema.md`](../docs/payload-schema.md)) and turns each into a
flat **feature vector** for the Phase-3 anomaly model.

Implemented (proposal §6.3):
- **Preprocessing** — Butterworth band-pass per vibration axis
  (`bandpass_filter`), removing DC/gravity drift and high-frequency noise.
- **Time-domain features** — mean, std, RMS, peak-to-peak, skewness, kurtosis.
- **Frequency-domain features (FFT)** — dominant frequency, spectral energy,
  and per-band energy (3 equal bands to Nyquist).
- 35 numeric features per window (x/y/z + temperature + metadata).

## Files
- `features.py` — filtering + feature extraction (`extract_features(payload)`).
- `subscriber.py` — MQTT consumer → `features.csv` (also an offline replay mode).
- `synth.py` — synthetic telemetry generator for offline testing.
- `test_features.py` — smoke test proving normal vs abnormal are separable.
- `config.py` — MQTT + filter settings (environment-overridable).

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements-backend.txt

# Offline smoke test (no broker):
python -m backend.test_features

# Offline replay of a JSONL telemetry file -> feature CSV:
python -m backend.subscriber --replay backend/out/telemetry_sample.jsonl

# Live against a broker:
python -m backend.subscriber --broker 127.0.0.1
```

Output CSV → `backend/out/features.csv` (one row per window).

## Sampling caveat (worth noting in the dissertation)
The firmware defaults to **50 Hz** sampling (per the proposal's starting point).
Nyquist is then 25 Hz, but a 4-cylinder engine's firing frequency at ~800 rpm is
~26.7 Hz — **above Nyquist**, so the true firing tone aliases and the
`dominant_freq` feature is not physically meaningful at this rate. Anomaly
detection still works (amplitude/energy/kurtosis separate clearly), but resolving
firing-frequency content requires raising `SAMPLE_RATE_HZ` (e.g. ≥ 1 kHz), which
the proposal explicitly anticipates ("adjusted after initial testing if higher
resolution is required"). Bump `SAMPLE_RATE_HZ` in `firmware/config.py` and
`FILTER_HIGH_HZ` in `backend/config.py` together when you do.
