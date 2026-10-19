"""Train the anomaly detector on normal-operation data and save the model.

    # From synthetic normal windows (no hardware/broker needed):
    python -m ml.train --synth 200

    # From a backend feature CSV (uses rows labelled test_condition == normal):
    python -m ml.train --from-csv backend/out/features.csv
"""

import argparse
import os

from backend.synth import make_window
from ml.dataset import (feature_names, features_from_payloads, to_matrix,
                        load_feature_csv)
from ml.detector import AnomalyDetector

MODEL_PATH = "ml/out/model.joblib"


def train_from_synth(n):
    payloads = [make_window(mode="normal", ts_ms=i, seed=i) for i in range(n)]
    feats = features_from_payloads(payloads)
    names = feature_names(feats[0])
    return to_matrix(feats, names), names


def train_from_csv(path):
    import pandas as pd
    df = pd.read_csv(path)
    if "test_condition" in df.columns:
        df = df[df["test_condition"] == "normal"]
    df.to_csv("/tmp/_normal_rows.csv", index=False)
    return load_feature_csv("/tmp/_normal_rows.csv")[:2]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--synth", type=int, metavar="N", help="train on N synthetic normal windows")
    ap.add_argument("--from-csv", help="train on normal rows of a feature CSV")
    ap.add_argument("--out", default=MODEL_PATH)
    ap.add_argument("--percentile", type=float, default=99.0,
                    help="threshold percentile of normal scores (default 99)")
    args = ap.parse_args()

    if args.from_csv:
        X, names = train_from_csv(args.from_csv)
    else:
        X, names = train_from_synth(args.synth or 200)

    det = AnomalyDetector(threshold_percentile=args.percentile).fit(X, names)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    det.save(args.out)
    print("Trained on %d normal windows, %d features." % (X.shape[0], X.shape[1]))
    print("Anomaly-score threshold: %.4f (%.0fth percentile of normal)"
          % (det.threshold, args.percentile))
    print("Saved model ->", args.out)


if __name__ == "__main__":
    main()
