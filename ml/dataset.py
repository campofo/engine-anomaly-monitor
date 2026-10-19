"""Turn telemetry/feature records into a numeric matrix for the model.

Reuses ``backend.features.extract_features`` so the ML stage sees exactly the
same features the live backend produces. Metadata columns (ids, timestamps,
labels) are excluded; everything else numeric is a model feature.
"""

import numpy as np
import pandas as pd

from backend.features import extract_features

# Columns that are metadata, not model features.
EXCLUDE = {"device_id", "ts_ms", "engine_state", "test_condition"}


def feature_names(feature_dict):
    """Stable, sorted list of numeric feature keys in a feature dict."""
    names = [k for k, v in feature_dict.items()
             if k not in EXCLUDE and isinstance(v, (int, float))]
    return sorted(names)


def to_matrix(feature_dicts, names):
    """Build an (n_samples, n_features) array from feature dicts."""
    return np.array([[float(fd.get(n, 0.0)) for n in names] for fd in feature_dicts])


def features_from_payloads(payloads):
    """Extract feature dicts from a list of telemetry payloads."""
    return [extract_features(p) for p in payloads]


def matrix_from_payloads(payloads, names=None):
    feats = features_from_payloads(payloads)
    if names is None:
        names = feature_names(feats[0])
    return to_matrix(feats, names), names


def load_feature_csv(path, names=None):
    """Load a backend feature CSV. Returns (X, names, dataframe)."""
    df = pd.read_csv(path)
    if names is None:
        names = sorted(c for c in df.columns
                       if c not in EXCLUDE and pd.api.types.is_numeric_dtype(df[c]))
    X = df[names].to_numpy(dtype=float)
    return X, names, df
