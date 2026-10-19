"""Train, evaluate, and produce Chapter-4 results and figures.

Reads ml/out/dataset.csv (from ml.build_dataset), trains the Isolation Forest on
a normal-only training split, evaluates on held-out normal + abnormal, writes
metrics to ml/out/results.json, and saves result figures to docs/figures/.

    python -m ml.make_results
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from backend.synth import make_window
from backend.features import extract_features
from ml.detector import AnomalyDetector

DATA = "ml/out/dataset.csv"
FIGDIR = "docs/figures/"
RESULTS = "ml/out/results.json"
SAMPLE_RATE = 50
WINDOW = 128

plt.rcParams.update({"font.family": "serif", "font.size": 11})
META = {"test_condition", "label", "source"}


def feature_cols(df):
    return sorted(c for c in df.columns if c not in META)


def main():
    os.makedirs(FIGDIR, exist_ok=True)
    df = pd.read_csv(DATA)
    cols = feature_cols(df)
    normal = df[df.label == 0].reset_index(drop=True)
    abnormal = df[df.label == 1].reset_index(drop=True)

    # train on 70% of normal, test on the rest + all abnormal
    rng = np.random.default_rng(42)
    idx = rng.permutation(len(normal))
    cut = int(0.7 * len(normal))
    train = normal.iloc[idx[:cut]]
    normal_test = normal.iloc[idx[cut:]]

    det = AnomalyDetector(threshold_percentile=99.0).fit(train[cols].to_numpy(float), cols)

    Xn = normal_test[cols].to_numpy(float)
    Xa = abnormal[cols].to_numpy(float)
    sn = det.anomaly_score(Xn)
    sa = det.anomaly_score(Xa)
    pred_n = sn > det.threshold          # false alarms
    pred_a = sa > det.threshold          # detections

    TN = int(np.sum(~pred_n)); FP = int(np.sum(pred_n))
    TP = int(np.sum(pred_a)); FN = int(np.sum(~pred_a))
    detection = TP / (TP + FN)
    false_alarm = FP / (FP + TN)
    accuracy = (TP + TN) / (TP + TN + FP + FN)
    window_s = WINDOW / SAMPLE_RATE
    results = {
        "n_train_normal": int(cut),
        "n_test_normal": int(len(normal_test)),
        "n_abnormal": int(len(abnormal)),
        "n_features": len(cols),
        "threshold": round(det.threshold, 4),
        "detection_rate": round(detection, 4),
        "false_alarm_rate": round(false_alarm, 4),
        "accuracy": round(accuracy, 4),
        "mean_score_normal": round(float(sn.mean()), 4),
        "mean_score_abnormal": round(float(sa.mean()), 4),
        "confusion": {"TP": TP, "FN": FN, "TN": TN, "FP": FP},
        "window_seconds": round(window_s, 3),
        "alert_latency_seconds": round(window_s, 3),
        "normal_source": str(df.source[df.label == 0].iloc[0]),
    }
    with open(RESULTS, "w") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps(results, indent=2))

    # ---- representative signals (for the signal-domain figures) ----
    nw = make_window(mode="normal", seed=7)
    aw = make_window(mode="abnormal", seed=7)
    t = np.arange(WINDOW) / SAMPLE_RATE
    nx = np.array(nw["accel"]["x"]); ax_ = np.array(aw["accel"]["x"])

    # Fig: vibration time-series
    plt.figure(figsize=(8, 3.2))
    plt.plot(t, nx, label="normal", lw=1)
    plt.plot(t, ax_, label="abnormal", lw=1, alpha=0.85)
    plt.xlabel("Time (s)"); plt.ylabel("Acceleration x (g)")
    plt.legend(); plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_timeseries.png", dpi=200); plt.close()

    # Fig: FFT spectrum
    freqs = np.fft.rfftfreq(WINDOW, 1 / SAMPLE_RATE)
    plt.figure(figsize=(8, 3.2))
    plt.plot(freqs, np.abs(np.fft.rfft(nx - nx.mean())), label="normal", lw=1)
    plt.plot(freqs, np.abs(np.fft.rfft(ax_ - ax_.mean())), label="abnormal", lw=1, alpha=0.85)
    plt.xlabel("Frequency (Hz)"); plt.ylabel("Magnitude")
    plt.legend(); plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_fft.png", dpi=200); plt.close()

    # Fig: feature box plots (RMS, kurtosis, spectral energy on x)
    picks = [("accel_x_rms", "RMS x (g)"), ("accel_x_kurtosis", "Kurtosis x"),
             ("accel_x_spectral_energy", "Spectral energy x")]
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.2))
    for axx, (col, title) in zip(axes, picks):
        axx.boxplot([normal[col].values, abnormal[col].values], tick_labels=["normal", "abnormal"])
        axx.set_title(title, fontsize=10)
    plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_features.png", dpi=200); plt.close()

    # Fig: anomaly score vs threshold over a normal->abnormal sequence
    seq = np.concatenate([sn, sa])
    plt.figure(figsize=(8, 3.2))
    plt.plot(range(len(sn)), sn, ".", ms=4, label="normal", color="#2a7")
    plt.plot(range(len(sn), len(seq)), sa, ".", ms=4, label="abnormal", color="#d33")
    plt.axhline(det.threshold, color="k", ls="--", lw=1, label="threshold")
    plt.xlabel("Window index"); plt.ylabel("Anomaly score")
    plt.legend(); plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_score.png", dpi=200); plt.close()

    # Fig: confusion matrix
    cm = np.array([[TN, FP], [FN, TP]])
    plt.figure(figsize=(4.2, 3.6))
    plt.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            plt.text(j, i, cm[i, j], ha="center", va="center",
                     color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=13)
    plt.xticks([0, 1], ["Pred normal", "Pred abnormal"])
    plt.yticks([0, 1], ["Actual normal", "Actual abnormal"])
    plt.tight_layout()
    plt.savefig(FIGDIR + "fig_result_confusion.png", dpi=200); plt.close()

    print("\nWrote results + 5 figures to", FIGDIR)


if __name__ == "__main__":
    main()
