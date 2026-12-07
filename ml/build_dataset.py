"""Assemble the normal-operation dataset for the one-class detector (Chapter 4).

The anomaly detector is a one-class / novelty model: it is trained only on
*normal* engine operation and flags anything that departs from the learned
normal envelope, so no fault examples are needed.

  * normal - the real normal-operation baseline captured from the ESP32
             (backend/out/real_normal.csv); falls back to generated normal
             windows (clearly marked source="sim") when no real capture exists.

No abnormal/fault rows are included: fault behaviour is not available and is
not fabricated. The detector's responsiveness to departures from normal is
examined separately by the labelled sensitivity probe in ml.make_results.

Writes ml/out/dataset.csv with the feature columns plus `label` (always 0 =
normal) and `source` (real|sim).

    python -m ml.build_dataset [--normal N]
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


def build(n_normal):
    # --- normal baseline: prefer the real captured data, else simulated ---
    if os.path.exists(REAL_NORMAL) and sum(1 for _ in open(REAL_NORMAL)) > 2:
        normal = pd.read_csv(REAL_NORMAL)
        normal_source = "real"
        print("Normal baseline: REAL capture %s (%d rows)" % (REAL_NORMAL, len(normal)))
    else:
        normal = _synth_rows("normal", n_normal, 0)
        normal_source = "sim"
        print("Normal baseline: SIMULATED (%d rows) - no real capture at %s yet"
              % (len(normal), REAL_NORMAL))

    normal = normal.copy()

    # Drop startup/handling transients from the real baseline: windows whose
    # overall vibration level is an extreme outlier (e.g. the sensor being set
    # down at the start of capture) are not representative of steady operation.
    if normal_source == "real":
        rms_cols = [c for c in ("accel_x_rms", "accel_y_rms", "accel_z_rms")
                    if c in normal.columns]
        if rms_cols:
            level = normal[rms_cols].sum(axis=1)
            # judge each engine state against its own median, so a louder state
            # (e.g. normal load) is not mistaken for a transient next to idle
            if "engine_state" in normal.columns:
                med = level.groupby(normal["engine_state"]).transform("median")
            else:
                med = level.median()
            keep = level <= 5 * med
            dropped = int((~keep).sum())
            if dropped:
                normal = normal[keep].reset_index(drop=True)
                print("Dropped %d startup/handling-transient window(s); %d clean "
                      "windows remain" % (dropped, len(normal)))

    normal["label"] = 0
    normal["source"] = normal_source

    # keep the numeric feature columns (incl. temperature_c), drop metadata
    feats = sorted(c for c in normal.columns
                   if c not in EXCLUDE and c not in ("label", "source")
                   and pd.api.types.is_numeric_dtype(normal[c]))
    cols = feats + ["label", "source"]
    data = normal[cols]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data.to_csv(OUT, index=False)
    print("Wrote %s: %d normal rows, %d features (source=%s)"
          % (OUT, len(data), len(feats), normal_source))
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--normal", type=int, default=400)
    args = ap.parse_args()
    build(args.normal)


if __name__ == "__main__":
    main()
