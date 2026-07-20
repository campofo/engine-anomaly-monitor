"""MQTT subscriber: telemetry windows -> feature vectors -> CSV.

Two modes:

    # Live: consume from an MQTT broker
    python -m backend.subscriber --broker 127.0.0.1

    # Offline: replay a JSONL file of telemetry payloads (no broker needed)
    python -m backend.subscriber --replay path/to/telemetry.jsonl

Each incoming window is passed through ``features.extract_features`` and appended
to ``FEATURES_CSV`` (config-configurable). The resulting CSV is the input to the
Phase-3 anomaly model.
"""

import argparse
import csv
import json
import os

from backend import config
from backend.features import extract_features


class FeatureWriter:
    """Appends feature dicts to a CSV, writing the header on first row."""

    def __init__(self, path):
        self.path = path
        self._fieldnames = None
        self._fh = None
        self._writer = None

    def write(self, features):
        if self._fh is None:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            self._fieldnames = list(features.keys())
            self._fh = open(self.path, "w", newline="")
            self._writer = csv.DictWriter(self._fh, fieldnames=self._fieldnames)
            self._writer.writeheader()
        self._writer.writerow({k: features.get(k) for k in self._fieldnames})
        self._fh.flush()

    def close(self):
        if self._fh is not None:
            self._fh.close()


def _summary(features):
    return "device=%s ts=%s cond=%s temp=%s rms_x=%.3f kurt_x=%.2f spec_x=%.1f" % (
        features.get("device_id"), features.get("ts_ms"),
        features.get("test_condition"), features.get("temperature_c"),
        features.get("accel_x_rms", 0.0), features.get("accel_x_kurtosis", 0.0),
        features.get("accel_x_spectral_energy", 0.0))


def handle_payload(payload, writer):
    features = extract_features(payload)
    writer.write(features)
    print(_summary(features))
    return features


def run_replay(path, writer):
    count = 0
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            handle_payload(json.loads(line), writer)
            count += 1
    print("Replayed %d windows -> %s" % (count, writer.path))


def run_live(broker, port, writer):
    import paho.mqtt.client as mqtt

    def on_connect(client, userdata, flags, rc, *args):
        print("Connected to MQTT %s:%d rc=%s" % (broker, port, rc))
        client.subscribe(config.TELEMETRY_TOPIC)
        print("Subscribed to", config.TELEMETRY_TOPIC)

    def on_message(client, userdata, msg):
        try:
            handle_payload(json.loads(msg.payload.decode()), writer)
        except Exception as err:
            print("Bad message on %s: %s" % (msg.topic, err))

    client = mqtt.Client()
    if config.MQTT_USER:
        client.username_pw_set(config.MQTT_USER, config.MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(broker, port, keepalive=60)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nStopping.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--broker", default=config.MQTT_HOST, help="MQTT broker host")
    parser.add_argument("--port", type=int, default=config.MQTT_PORT)
    parser.add_argument("--replay", help="JSONL file of telemetry payloads (offline)")
    parser.add_argument("--out", default=config.FEATURES_CSV, help="feature CSV path")
    args = parser.parse_args()

    writer = FeatureWriter(args.out)
    try:
        if args.replay:
            run_replay(args.replay, writer)
        else:
            run_live(args.broker, args.port, writer)
    finally:
        writer.close()


if __name__ == "__main__":
    main()
