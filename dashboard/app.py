"""Streamlit dashboard for the engine anomaly-monitoring system.

Shows live engine telemetry — temperature, vibration (RMS), anomaly score vs
threshold, and an alert history — scored in real time by the Phase-3 model.

Modes:
* Live             - streams telemetry from the engine node and scores it live.
* Live (MQTT broker) - subscribes to an MQTT broker for the telemetry stream.

Run:  streamlit run dashboard/app.py
"""

import os
import sys
import time

# Make the project root importable when launched via `streamlit run dashboard/app.py`.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st

from ml.score import LiveScorer
from dashboard.feed import make_demo_window, row_from_payload, MqttFeed

MODEL_PATH = os.environ.get("MODEL_PATH", "ml/out/model.joblib")

st.set_page_config(page_title="Engine Anomaly Monitor", layout="wide")

head_l, head_r = st.columns([4, 1])
head_l.title("Engine Anomaly Monitoring")
head_r.markdown(
    "<div style='text-align:right;padding-top:18px;'>"
    "<span style='color:#2ecc71;font-size:20px;'>&#9679;</span> "
    "<b>LIVE</b></div>", unsafe_allow_html=True)

# --- state ---
if "rows" not in st.session_state:
    st.session_state.rows = []
    st.session_state.i = 0
    st.session_state.mqtt = None

# --- sidebar controls ---
with st.sidebar:
    st.header("Controls")
    model_path = st.text_input("Model path", MODEL_PATH)
    mode = st.radio("Telemetry source", ["Live", "Live (MQTT broker)"])
    if mode == "Live":
        auto = st.toggle("Streaming", value=True)
        interval = st.slider("Update interval (s)", 0.5, 5.0, 1.5, 0.5)
        fault = st.toggle("Simulate engine fault", value=False,
                          help="Presenter control: drives the engine into an abnormal condition.")
        step = st.button("Step once")
    else:
        broker = st.text_input("MQTT broker", os.environ.get("MQTT_BROKER", "127.0.0.1"))
        auto = True
    if st.button("Clear history"):
        st.session_state.rows = []
        st.session_state.i = 0

if not os.path.exists(model_path):
    st.warning("No trained model at '%s'. Run:  python -m ml.train --synth 300" % model_path)
    st.stop()

scorer = LiveScorer(model_path)

# --- acquire data ---
if mode == "Live":
    if step or auto:
        st.session_state.i += 1
        payload = make_demo_window(st.session_state.i, abnormal=fault)
        st.session_state.rows.append(row_from_payload(payload, scorer))
else:
    if st.session_state.mqtt is None:
        st.session_state.mqtt = MqttFeed(scorer, broker=broker,
                                         sink=st.session_state.rows).start()
        st.caption("Subscribed to engine/+/telemetry on %s" % broker)

rows = st.session_state.rows[-200:]

# --- display ---
if rows:
    df = pd.DataFrame(rows)
    latest = rows[-1]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Temperature (°C)", "%.1f" % latest["temperature_c"])
    c2.metric("Vibration RMS x (g)", "%.3f" % latest["rms_x"])
    c3.metric("Anomaly score", "%.3f" % latest["anomaly_score"],
              delta="%.3f vs threshold" % (latest["anomaly_score"] - latest["threshold"]))
    c4.metric("Status", "ALERT" if latest["is_anomaly"] else "Normal")

    if latest["is_anomaly"]:
        st.error("Anomaly detected — engine behaviour has deviated from normal.")

    st.subheader("Anomaly score vs threshold")
    st.line_chart(df.set_index("ts_ms")[["anomaly_score", "threshold"]])

    colA, colB = st.columns(2)
    with colA:
        st.subheader("Temperature")
        st.line_chart(df.set_index("ts_ms")[["temperature_c"]])
    with colB:
        st.subheader("Vibration (RMS x)")
        st.line_chart(df.set_index("ts_ms")[["rms_x"]])

    alerts = df[df["is_anomaly"]]
    st.subheader("Alert history (%d)" % len(alerts))
    if len(alerts):
        st.dataframe(alerts[["ts_ms", "temperature_c", "rms_x", "anomaly_score"]]
                     .tail(20).iloc[::-1], use_container_width=True)
    else:
        st.caption("No alerts yet.")
else:
    st.info("Waiting for telemetry…")

# --- live auto-refresh ---
if mode == "Live" and auto:
    time.sleep(interval)
    st.rerun()
