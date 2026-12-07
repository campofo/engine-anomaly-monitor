"""Train, evaluate, and produce Chapter-4 results and figures (one-class).

The detector is trained on REAL normal-operation data only (captured from the
running engine). With no fault data available, the evaluation reports what
normal data alone can establish:

  1. False-alarm rate on a held-out normal split (the one measurable error
     rate), with the threshold calibrated from the normal training scores.
  2. A sensitivity probe: real held-out normal windows are perturbed in feature
     space by a controlled, clearly-labelled factor (vibration amplitude and
     energy scaled up, temperature raised) and the mean anomaly score is tracked
     as the perturbation grows, showing the detector responds as readings depart
     from the learned normal envelope. These perturbations are controlled
     probes, NOT real fault measurements.

Reads ml/out/dataset.csv (from ml.build_dataset) and the raw real capture
backend/out/real_normal.csv (for the time-domain figures), writes metrics to
ml/out/results.json and the trained model to ml/out/model.joblib, and saves
figures to docs/figures/.

    python -m ml.make_results
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ml.detector import AnomalyDetector

DATA = "ml/out/dataset.csv"
REALCSV = "backend/out/real_normal.csv"   # raw real capture, for time-domain figures
FIGDIR = "docs/figures/"
RESULTS = "ml/out/results.json"
MODEL = "ml/out/model.joblib"
SAMPLE_RATE = 50
WINDOW = 128

plt.rcParams.update({"font.family": "serif", "font.size": 11})
META = {"label", "source"}

# Feature-group suffixes for the feature-space perturbation.
AMP_SUFFIX = ("_rms", "_std", "_ptp")                       # scale with amplitude (x k)
ENERGY_SUFFIX = ("_spectral_energy", "_band_energy_0",
                 "_band_energy_1", "_band_energy_2")        # scale with power (x k^2)

# Perturbation levels for the sensitivity probe (1.0 = unperturbed real normal).
PROBE_FACTORS = [1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0]


def feature_cols(df):
    return sorted(c for c in df.columns if c not in META)


def perturb_row(values, cols, factor):
    """Push a real normal feature vector away from normal by `factor`.

    Amplitude features scale with the factor, energy features with its square
    (energy ~ amplitude^2), and temperature is raised in proportion. factor=1
    leaves the window unchanged. This is a controlled probe, not a real fault.
    """
    out = values.astype(float).copy()
    for j, c in enumerate(cols):
        if c.endswith(AMP_SUFFIX):
            out[j] *= factor
        elif c.endswith(ENERGY_SUFFIX):
            out[j] *= factor * factor
        elif c == "temperature_c":
            out[j] += (factor - 1.0) * 8.0
    return out


def main():
    os.makedirs(FIGDIR, exist_ok=True)
    df = pd.read_csv(DATA)
    cols = feature_cols(df)
    normal_source = str(df.source.iloc[0]) if "source" in df else "sim"

    # ---- train on 70% of normal, hold out 30% of normal for false-alarm ----
    rng = np.random.default_rng(42)
    idx = rng.permutation(len(df))
    cut = int(0.7 * len(df))
    train = df.iloc[idx[:cut]]
    normal_test = df.iloc[idx[cut:]]

    det = AnomalyDetector(threshold_percentile=99.0).fit(train[cols].to_numpy(float), cols)
    det.save(MODEL)

    Xtest = normal_test[cols].to_numpy(float)
    sn = det.anomaly_score(Xtest)
    flagged = sn > det.threshold                      # false alarms on normal
    FP = int(np.sum(flagged)); TN = int(np.sum(~flagged))
    false_alarm = FP / (FP + TN)

    # ---- sensitivity probe: perturb the REAL held-out normal windows ----
    probe_scores = {}
    for fct in PROBE_FACTORS:
        Xp = np.array([perturb_row(Xtest[i], cols, fct) for i in range(len(Xtest))])
        s = det.anomaly_score(Xp)
        probe_scores[fct] = {"mean": float(s.mean()), "std": float(s.std()),
                             "flagged_frac": float(np.mean(s > det.threshold))}
    crossed = [f for f in PROBE_FACTORS if probe_scores[f]["mean"] > det.threshold]
    detect_factor = min(crossed) if crossed else None

    window_s = WINDOW / SAMPLE_RATE
    results = {
        "approach": "one-class novelty detection (Isolation Forest), trained on normal only",
        "normal_source": normal_source,
        "n_train_normal": int(cut),
        "n_test_normal": int(len(normal_test)),
        "n_features": len(cols),
        "threshold": round(det.threshold, 4),
        "threshold_percentile": det.threshold_percentile,
        "false_alarm_rate": round(false_alarm, 4),
        "mean_score_normal_test": round(float(sn.mean()), 4),
        "false_alarms": {"FP": FP, "TN": TN},
        "probe_source": "real (feature-space perturbation of held-out normal)",
        "sensitivity_probe": {str(k): {kk: round(vv, 4) for kk, vv in v.items()}
                              for k, v in probe_scores.items()},
        "detect_factor": detect_factor,
        "window_seconds": round(window_s, 3),
        "alert_latency_seconds": round(window_s, 3),
    }
    with open(RESULTS, "w") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps(results, indent=2))

    # =================== figures (all from the real capture) ===================
    real = pd.read_csv(REALCSV)
    if "ts_ms" in real:
        real = real.sort_values("ts_ms").reset_index(drop=True)
    elapsed_min = np.arange(len(real)) * window_s / 60.0
    states = real["engine_state"] if "engine_state" in real else None

    # Fig: engine temperature over the capture (warm-up)
    plt.figure(figsize=(8, 3.2))
    plt.plot(elapsed_min, real["temperature_c"], lw=1.2, color="#c33")
    plt.xlabel("Time (min)"); plt.ylabel("Temperature (°C)")
    plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_temperature.png", dpi=200); plt.close()

    # Fig: overall vibration level over the capture, by engine state
    rms_cols = [c for c in ("accel_x_rms", "accel_y_rms", "accel_z_rms") if c in real]
    vib = real[rms_cols].sum(axis=1)
    plt.figure(figsize=(8, 3.2))
    if states is not None:
        for st in states.unique():
            m = (states == st).values
            plt.plot(elapsed_min[m], vib[m], ".", ms=5, label=str(st))
        plt.legend(title="engine state")
    else:
        plt.plot(elapsed_min, vib, ".", ms=5)
    plt.xlabel("Time (min)"); plt.ylabel("Vibration RMS (g, sum of axes)")
    plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_vibration.png", dpi=200); plt.close()

    # Fig: distribution of key features across the real normal windows
    picks = [("accel_x_rms", "RMS x (g)"), ("accel_x_kurtosis", "Kurtosis x"),
             ("accel_x_spectral_energy", "Spectral energy x")]
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.2))
    for axx, (col, title) in zip(axes, picks):
        if col in df:
            axx.hist(df[col].values, bins=24, color="#2a7", alpha=0.85)
        axx.set_title(title, fontsize=10); axx.set_ylabel("count")
    plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_features.png", dpi=200); plt.close()

    # Fig: anomaly scores on held-out normal vs the calibrated threshold
    plt.figure(figsize=(8, 3.2))
    plt.plot(range(len(sn)), sn, ".", ms=5, label="held-out normal", color="#2a7")
    plt.axhline(det.threshold, color="k", ls="--", lw=1, label="threshold (99th pct)")
    plt.xlabel("Window index"); plt.ylabel("Anomaly score")
    plt.legend(); plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_score.png", dpi=200); plt.close()

    # Fig: sensitivity probe - mean score vs perturbation factor
    fs = PROBE_FACTORS
    means = [probe_scores[f]["mean"] for f in fs]
    stds = [probe_scores[f]["std"] for f in fs]
    plt.figure(figsize=(7.2, 3.6))
    plt.errorbar(fs, means, yerr=stds, marker="o", lw=1.3, capsize=3, color="#333")
    plt.axhline(det.threshold, color="#d33", ls="--", lw=1, label="threshold")
    plt.xlabel("Perturbation factor (1.0 = real normal)"); plt.ylabel("Mean anomaly score")
    plt.legend(); plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_sensitivity.png", dpi=200); plt.close()

    print("\nWrote results + 5 figures to", FIGDIR)


if __name__ == "__main__":
    main()
