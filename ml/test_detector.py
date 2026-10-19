"""Offline smoke test for the anomaly detector (no hardware/broker).

Trains on synthetic normal windows, then checks that held-out abnormal windows
are flagged and normal windows mostly are not. Run: python -m ml.test_detector
"""

import tempfile

from backend.synth import make_window
from ml.dataset import feature_names, features_from_payloads, to_matrix
from ml.detector import AnomalyDetector
from ml.evaluate import evaluate
from ml.score import LiveScorer


def main():
    # Train on normal-only synthetic data.
    payloads = [make_window(mode="normal", ts_ms=i, seed=i) for i in range(200)]
    feats = features_from_payloads(payloads)
    names = feature_names(feats[0])
    det = AnomalyDetector().fit(to_matrix(feats, names), names)

    metrics = evaluate(det, n=100)
    assert metrics["detection"] >= 0.8, "abnormal windows should mostly be flagged"
    assert metrics["false_alarm"] <= 0.10, "normal false-alarm rate should be low"

    # Round-trip save/load + single-payload scoring.
    with tempfile.NamedTemporaryFile(suffix=".joblib", delete=False) as fh:
        det.save(fh.name)
        scorer = LiveScorer(fh.name)
    r_norm = scorer.score_payload(make_window(mode="normal", ts_ms=9, seed=9))
    r_abn = scorer.score_payload(make_window(mode="abnormal", ts_ms=9, seed=9))
    assert r_abn["anomaly_score"] > r_norm["anomaly_score"]
    assert r_abn["is_anomaly"] is True

    print("\nOK: detector trains, flags abnormal, and scores single payloads.")


if __name__ == "__main__":
    main()
