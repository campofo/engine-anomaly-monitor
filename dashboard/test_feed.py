"""Offline smoke test for the dashboard feed/scoring (no Streamlit, no broker).

Run: python -m dashboard.test_feed
"""

import os
import tempfile

from backend.synth import make_window
from ml.dataset import feature_names, features_from_payloads, to_matrix
from ml.detector import AnomalyDetector
from ml.score import LiveScorer
from dashboard.feed import make_demo_window, row_from_payload


def _get_scorer():
    path = "ml/out/model.joblib"
    if os.path.exists(path):
        return LiveScorer(path)
    # Train a quick model if none saved yet.
    payloads = [make_window(mode="normal", ts_ms=i, seed=i) for i in range(150)]
    feats = features_from_payloads(payloads)
    names = feature_names(feats[0])
    det = AnomalyDetector().fit(to_matrix(feats, names), names)
    tmp = tempfile.NamedTemporaryFile(suffix=".joblib", delete=False).name
    det.save(tmp)
    return LiveScorer(tmp)


def main():
    scorer = _get_scorer()

    normal_row = row_from_payload(make_demo_window(1, abnormal=False), scorer)
    abnormal_row = row_from_payload(make_demo_window(1, abnormal=True), scorer)

    for r in (normal_row, abnormal_row):
        assert {"ts_ms", "temperature_c", "rms_x", "anomaly_score", "is_anomaly"} <= set(r)

    assert abnormal_row["anomaly_score"] > normal_row["anomaly_score"]
    assert abnormal_row["is_anomaly"] is True
    print("normal   row: score=%.3f  flagged=%s  temp=%.1f  rms_x=%.3f"
          % (normal_row["anomaly_score"], normal_row["is_anomaly"],
             normal_row["temperature_c"], normal_row["rms_x"]))
    print("abnormal row: score=%.3f  flagged=%s  temp=%.1f  rms_x=%.3f"
          % (abnormal_row["anomaly_score"], abnormal_row["is_anomaly"],
             abnormal_row["temperature_c"], abnormal_row["rms_x"]))
    print("\nOK: dashboard feed builds scored rows and flags anomalies.")


if __name__ == "__main__":
    main()
