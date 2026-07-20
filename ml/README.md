# ML — Anomaly Detection (Phase 3, stub)

Trains unsupervised models on **normal-operation** features and scores live
windows (per proposal §6.4).

Planned:
- Isolation Forest (scikit-learn) as the primary detector.
- Autoencoder (TensorFlow/Keras) using reconstruction error, evaluated as an
  alternative.
- Threshold-based anomaly scoring feeding the dashboard/alerts.

_Not implemented yet — this phase delivers the ESP32 firmware only._
