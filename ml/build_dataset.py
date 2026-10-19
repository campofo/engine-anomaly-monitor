"""Assemble a labelled evaluation dataset for Chapters 4-5.

Hybrid dataset:
  * normal   - the real normal-operation baseline captured from the ESP32
               (backend/out/real_normal.csv); falls back to generated normal
               windows if no real capture exists yet.
  * abnormal - fault conditions reproduced under controlled simulation
               (looseness / raised vibration / elevated temperature), because
               inducing real faults on a running engine is unsafe.

Writes ml/out/dataset.csv with the feature columns plus `label` (0=normal,
1=abnormal), `test_condition`, and `source` (real|sim).

    python -m ml.build_dataset [--normal N] [--abnormal M]
"""

import argparse
import os

import pandas as pd

from backend.synth import make_window
from ml.dataset import EXCLUDE, feature_names, features_from_payloads

REAL_NORMAL = "backend/out/real_normal.csv"
OUT = "ml/out/dataset.csv"


def _synth_rows(mode, n, seed0):
    payloads = [make_window(mode=mode, ts_ms=seed0 + i, seed=seed0 + i) for i in range(n)]
    return pd.DataFrame(features_from_payloads(payloads))


def build(n_normal, n_abnormal):
    # --- normal baseline: prefer the real captured data ---
    if os.path.exists(REAL_NORMAL) and sum(1 for _ in open(REAL_NORMAL)) > 2:
        normal = pd.read_csv(REAL_NORMAL)
        normal_source = "real"
        print("Normal baseline: REAL capture %s (%d rows)" % (REAL_NORMAL, len(normal)))
    else:
        normal = _synth_rows("normal", n_normal, 0)
        normal_source = "sim"
        print("Normal baseline: generated (%d rows) - no real capture at %s yet"
              % (len(normal), REAL_NORMAL))

    # --- abnormal: controlled simulated fault conditions ---
    abnormal = _synth_rows("abnormal", n_abnormal, 100_000)
    print("Abnormal (controlled/simulated): %d rows" % len(abnormal))

    normal = normal.copy(); normal["label"] = 0; normal["source"] = normal_source
    abnormal = abnormal.copy(); abnormal["label"] = 1; abnormal["source"] = "sim"

    # keep only shared feature columns + metadata/label/source
    feats = feature_names({c: 0.0 for c in normal.columns if c not in EXCLUDE
                           and c not in ("label", "source")})
    keep = feats + ["temperature_c"] if "temperature_c" not in feats else feats
    keep = sorted(set(feats))
    cols = keep + ["test_condition", "label", "source"]
    for df in (normal, abnormal):
        if "test_condition" not in df:
            df["test_condition"] = "normal"
    data = pd.concat([normal[cols], abnormal[cols]], ignore_index=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data.to_csv(OUT, index=False)
    print("Wrote %s: %d rows (%d normal, %d abnormal), %d features"
          % (OUT, len(data), len(normal), len(abnormal), len(keep)))
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--normal", type=int, default=300)
    ap.add_argument("--abnormal", type=int, default=150)
    args = ap.parse_args()
    build(args.normal, args.abnormal)


if __name__ == "__main__":
    main()
