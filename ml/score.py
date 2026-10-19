"""Score a single telemetry window with a trained detector.

Used by the dashboard / live pipeline to turn a telemetry payload into an
anomaly score and an alert flag.
"""

from ml.dataset import EXCLUDE  # noqa: F401 (kept for API symmetry)
from ml.dataset import to_matrix
from backend.features import extract_features
from ml.detector import AnomalyDetector


class LiveScorer:
    def __init__(self, model_path):
        self.det = AnomalyDetector.load(model_path)

    def score_payload(self, payload):
        """Return {anomaly_score, is_anomaly, threshold} for one telemetry window."""
        feats = extract_features(payload)
        X = to_matrix([feats], self.det.feature_names)
        score = float(self.det.anomaly_score(X)[0])
        return {
            "anomaly_score": score,
            "threshold": self.det.threshold,
            "is_anomaly": bool(score > self.det.threshold),
        }
