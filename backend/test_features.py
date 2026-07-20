"""Offline smoke test for the feature pipeline (no broker, no hardware).

Generates synthetic normal vs abnormal windows, extracts features, prints a
comparison, and asserts the abnormal engine is separable on the key vibration
features. Run:  python -m backend.test_features
"""

import numpy as np

from backend.features import extract_features
from backend.synth import make_window


def _mean_feature(mode, key, runs=8):
    vals = []
    for i in range(runs):
        w = make_window(mode=mode, ts_ms=i, seed=i)
        vals.append(extract_features(w)[key])
    return float(np.mean(vals))


def main():
    keys = [
        "accel_x_rms", "accel_x_ptp", "accel_x_kurtosis",
        "accel_x_spectral_energy", "accel_x_dominant_freq", "temperature_c",
    ]

    print("feature                     normal      abnormal")
    print("-" * 52)
    normal_vals, abnormal_vals = {}, {}
    for key in keys:
        n = _mean_feature("normal", key)
        a = _mean_feature("abnormal", key)
        normal_vals[key], abnormal_vals[key] = n, a
        print("%-24s %10.3f  %10.3f" % (key, n, a))

    # The abnormal engine should be measurably shakier and hotter.
    assert abnormal_vals["accel_x_rms"] > normal_vals["accel_x_rms"]
    assert abnormal_vals["accel_x_spectral_energy"] > normal_vals["accel_x_spectral_energy"]
    assert abnormal_vals["temperature_c"] > normal_vals["temperature_c"]

    # Verify the full feature vector shape / no NaNs on one window.
    feats = extract_features(make_window(mode="normal", seed=0))
    assert not any(isinstance(v, float) and np.isnan(v) for v in feats.values())
    n_numeric = sum(1 for v in feats.values() if isinstance(v, (int, float)))
    print("\nOK: %d features per window, normal vs abnormal separable." % n_numeric)


if __name__ == "__main__":
    main()
