# ML — Anomaly Detection (Phase 3)

Trains an unsupervised model on **normal-operation** features and scores live
windows (proposal §6.4). Consumes the feature vectors produced by `backend/`
(see [`../docs/payload-schema.md`](../docs/payload-schema.md) and
`backend/features.py`).

Implemented:
- **Isolation Forest** (scikit-learn) trained on normal-operation data only.
- Per-window **anomaly score** (higher = more anomalous) with a **threshold**
  calibrated from the normal-score distribution (default 99th percentile, so the
  expected false-alarm rate on normal data is ~1%).
- Model persistence (scaler + model + threshold + feature names) via joblib.
- Single-payload scoring for the live dashboard (`LiveScorer`).

## Files
- `dataset.py` — turns telemetry payloads / feature CSVs into a numeric matrix
  (reuses `backend.features.extract_features`).
- `detector.py` — `AnomalyDetector` (fit / anomaly_score / predict / save / load).
- `train.py` — trains on synthetic or CSV normal data → `ml/out/model.joblib`.
- `evaluate.py` — detection rate, false-alarm rate, accuracy on normal vs abnormal.
- `score.py` — `LiveScorer.score_payload()` for one telemetry window.
- `test_detector.py` — offline smoke test.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements-ml.txt -r ../requirements-backend.txt

python -m ml.train --synth 300          # train + save model
python -m ml.evaluate --model ml/out/model.joblib
python -m ml.test_detector              # offline smoke test
```

## Validation result (synthetic normal vs abnormal)
Trained on normal-only data, evaluated on 100 normal + 100 abnormal windows:

| Metric | Value |
|---|---|
| Detection rate (abnormal flagged) | 100% |
| False-alarm rate (normal flagged) | 1% |
| Overall accuracy | 99.5% |

These are **bench/simulation** figures from the synthetic generator, not live
engine data. An autoencoder alternative (per the proposal) can be added behind
the same `AnomalyDetector` interface.
