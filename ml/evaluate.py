"""Evaluate a trained detector on held-out normal and abnormal windows.

Reports detection rate, false-alarm rate, and overall accuracy.

    python -m ml.evaluate            # trains fresh on synth, then evaluates
    python -m ml.evaluate --model ml/out/model.joblib
"""

import argparse

import numpy as np

from backend.synth import make_window
from ml.dataset import feature_names, features_from_payloads, to_matrix
from ml.detector import AnomalyDetector


def _matrix(mode, n, seed0, names=None):
    payloads = [make_window(mode=mode, ts_ms=seed0 + i, seed=seed0 + i) for i in range(n)]
    feats = features_from_payloads(payloads)
    if names is None:
        names = feature_names(feats[0])
    return to_matrix(feats, names), names


def evaluate(det, n=100):
    Xn, names = _matrix("normal", n, 10_000, det.feature_names)
    Xa, _ = _matrix("abnormal", n, 20_000, det.feature_names)

    normal_flags = det.predict(Xn)      # True = (wrongly) flagged
    abnormal_flags = det.predict(Xa)    # True = (correctly) flagged

    false_alarm = float(np.mean(normal_flags))
    detection = float(np.mean(abnormal_flags))
    accuracy = float(np.mean(np.concatenate([~normal_flags, abnormal_flags])))

    print("Evaluated on %d normal + %d abnormal windows" % (n, n))
    print("  Detection rate (abnormal flagged):   %.1f%%" % (100 * detection))
    print("  False-alarm rate (normal flagged):   %.1f%%" % (100 * false_alarm))
    print("  Overall accuracy:                     %.1f%%" % (100 * accuracy))
    print("  Mean anomaly score  normal=%.3f  abnormal=%.3f  (threshold=%.3f)"
          % (det.anomaly_score(Xn).mean(), det.anomaly_score(Xa).mean(), det.threshold))
    return {"detection": detection, "false_alarm": false_alarm, "accuracy": accuracy}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", help="path to a saved model; if omitted, trains on synth")
    ap.add_argument("--n", type=int, default=100)
    args = ap.parse_args()

    if args.model:
        det = AnomalyDetector.load(args.model)
    else:
        X, names = _matrix("normal", 200, 0)
        det = AnomalyDetector().fit(X, names)
    evaluate(det, args.n)


if __name__ == "__main__":
    main()
