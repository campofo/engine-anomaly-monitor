"""Synthetic telemetry generator for offline testing (no broker/hardware).

Produces payloads matching ``docs/payload-schema.md`` for a `normal` or
`abnormal` engine, so the feature pipeline and subscriber can be exercised
end-to-end on a laptop.
"""

import numpy as np


def make_window(mode="normal", device_id="esp32-engine-sim", sample_rate_hz=50,
                window_size=128, ts_ms=0, rpm=800, seed=None):
    rng = np.random.default_rng(seed)
    t = np.arange(window_size) / sample_rate_hz
    f0 = (rpm / 60.0) * 2.0  # firing frequency, 4-cyl 4-stroke

    if mode == "abnormal":
        amp, harmonic, noise, temp = 0.45, 0.30, 0.08, 104.0
    else:
        amp, harmonic, noise, temp = 0.12, 0.0, 0.03, 82.0

    base = amp * np.sin(2 * np.pi * f0 * t)
    harm = harmonic * np.sin(2 * np.pi * 2 * f0 * t)

    x = base + rng.uniform(-noise, noise, window_size)
    y = 0.6 * base + harm + rng.uniform(-noise, noise, window_size)
    z = 1.0 + 0.5 * base + rng.uniform(-noise, noise, window_size)

    return {
        "device_id": device_id,
        "ts_ms": int(ts_ms),
        "sample_rate_hz": sample_rate_hz,
        "n": window_size,
        "accel": {"x": x.tolist(), "y": y.tolist(), "z": z.tolist()},
        "temperature_c": float(temp + rng.uniform(-0.5, 0.5)),
        "engine_state": "idle",
        "test_condition": mode,
    }


def write_jsonl(path, windows):
    import json
    import os
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as fh:
        for w in windows:
            fh.write(json.dumps(w) + "\n")
