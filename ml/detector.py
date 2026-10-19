"""Unsupervised anomaly detector (Isolation Forest).

Trained only on normal-operation features. Produces an anomaly score per window
(higher = more anomalous) and flags a window when the score exceeds a threshold
calibrated from the normal-data score distribution.
"""

import joblib
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class AnomalyDetector:
    def __init__(self, n_estimators=200, contamination="auto", random_state=42,
                 threshold_percentile=99.0):
        self.n_estimators = n_estimators
        self.contamination = contamination
        self.random_state = random_state
        self.threshold_percentile = threshold_percentile
        self.scaler = None
        self.model = None
        self.threshold = None
        self.feature_names = None

    def fit(self, X, feature_names=None):
        """Fit on normal-operation data X and calibrate the threshold."""
        X = np.asarray(X, dtype=float)
        self.feature_names = list(feature_names) if feature_names is not None else None
        self.scaler = StandardScaler().fit(X)
        Xs = self.scaler.transform(X)
        self.model = IsolationForest(
            n_estimators=self.n_estimators, contamination=self.contamination,
            random_state=self.random_state).fit(Xs)
        # Calibrate threshold: flag scores above the Nth percentile of normal scores,
        # so the expected false-alarm rate on normal data is ~ (100 - percentile)%.
        train_scores = self.anomaly_score(X)
        self.threshold = float(np.percentile(train_scores, self.threshold_percentile))
        return self

    def anomaly_score(self, X):
        """Higher means more anomalous."""
        X = np.asarray(X, dtype=float)
        return -self.model.score_samples(self.scaler.transform(X))

    def predict(self, X):
        """Boolean array: True where a window is flagged as anomalous."""
        return self.anomaly_score(X) > self.threshold

    def save(self, path):
        joblib.dump({
            "scaler": self.scaler, "model": self.model, "threshold": self.threshold,
            "feature_names": self.feature_names,
            "threshold_percentile": self.threshold_percentile,
        }, path)

    @classmethod
    def load(cls, path):
        blob = joblib.load(path)
        det = cls(threshold_percentile=blob.get("threshold_percentile", 99.0))
        det.scaler = blob["scaler"]
        det.model = blob["model"]
        det.threshold = blob["threshold"]
        det.feature_names = blob["feature_names"]
        return det
