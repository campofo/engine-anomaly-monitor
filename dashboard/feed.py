"""Data sources and row-building for the dashboard (no Streamlit dependency).

Kept separate from the UI so the scoring/feed logic is unit-testable.
"""

import time

import numpy as np

from backend.synth import make_window


def make_demo_window(i, abnormal=False):
    """One synthetic telemetry window, timestamped now."""
    return make_window(mode="abnormal" if abnormal else "normal",
                       ts_ms=int(time.time() * 1000), seed=i)


def row_from_payload(payload, scorer):
    """Flatten a telemetry window + its anomaly score into a dashboard row."""
    s = scorer.score_payload(payload)
    xs = payload["accel"]["x"]
    rms_x = float(np.sqrt(np.mean(np.square(xs))))
    return {
        "ts_ms": payload["ts_ms"],
        "temperature_c": payload["temperature_c"],
        "rms_x": rms_x,
        "engine_state": payload.get("engine_state"),
        "test_condition": payload.get("test_condition"),
        "anomaly_score": s["anomaly_score"],
        "threshold": s["threshold"],
        "is_anomaly": s["is_anomaly"],
    }


class MqttFeed:
    """Background MQTT subscriber that appends scored rows to a shared list.

    Used by the live dashboard mode. Requires paho-mqtt and a reachable broker.
    """

    def __init__(self, scorer, broker="127.0.0.1", port=1883,
                 topic="engine/+/telemetry", sink=None):
        self.scorer = scorer
        self.broker = broker
        self.port = port
        self.topic = topic
        self.sink = sink if sink is not None else []
        self._client = None

    def start(self):
        import json
        import paho.mqtt.client as mqtt

        def on_connect(client, userdata, flags, rc, *a):
            client.subscribe(self.topic)

        def on_message(client, userdata, msg):
            try:
                payload = json.loads(msg.payload.decode())
                self.sink.append(row_from_payload(payload, self.scorer))
            except Exception:
                pass

        self._client = mqtt.Client()
        self._client.on_connect = on_connect
        self._client.on_message = on_message
        self._client.connect(self.broker, self.port, keepalive=60)
        self._client.loop_start()
        return self

    def stop(self):
        if self._client:
            self._client.loop_stop()
            self._client.disconnect()
