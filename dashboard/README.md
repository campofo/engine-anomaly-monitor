# Dashboard & Alerts (Phase 4)

Real-time Streamlit dashboard that scores live telemetry with the Phase-3 model
and shows readings, anomaly scores, and alerts (proposal §6.5).

Implemented:
- **Live metrics** — temperature, vibration RMS, latest anomaly score, status.
- **Charts** — anomaly score vs threshold, temperature, and vibration over time.
- **Alert history** — table of windows that crossed the threshold.
- **Two modes** — *Demo* (synthetic windows scored live, no hardware/broker) and
  *Live* (subscribes to the MQTT broker and scores real telemetry).

## Files
- `app.py` — the Streamlit UI (`streamlit run dashboard/app.py`).
- `feed.py` — data sources + row/scoring logic (no Streamlit dep): synthetic
  windows and an MQTT background subscriber.
- `test_feed.py` — offline smoke test.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements-dashboard.txt -r ../requirements-ml.txt -r ../requirements-backend.txt

python -m ml.train --synth 300       # ensure a model exists at ml/out/model.joblib
streamlit run dashboard/app.py       # open the dashboard
python -m dashboard.test_feed        # offline smoke test (no browser)
```

In **Demo** mode, toggle *Inject abnormal condition* and *Auto-run* to watch the
anomaly score cross the threshold and raise an alert. In **Live** mode, point it
at your MQTT broker and run the ESP32 (or `backend/subscriber.py`'s source).
