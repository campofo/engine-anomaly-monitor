"""Backend configuration (environment-overridable)."""

import os


# --- MQTT ---------------------------------------------------------------
MQTT_HOST = os.environ.get("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
MQTT_USER = os.environ.get("MQTT_USER") or None
MQTT_PASSWORD = os.environ.get("MQTT_PASSWORD") or None
TELEMETRY_TOPIC = os.environ.get("TELEMETRY_TOPIC", "engine/+/telemetry")

# --- Preprocessing / filtering ------------------------------------------
# Butterworth band-pass applied to each vibration axis before feature
# extraction: removes DC/gravity drift (low cut) and high-frequency noise
# (high cut). High cut is clamped below Nyquist at runtime.
FILTER_LOW_HZ = float(os.environ.get("FILTER_LOW_HZ", "2.0"))
FILTER_HIGH_HZ = float(os.environ.get("FILTER_HIGH_HZ", "20.0"))
FILTER_ORDER = int(os.environ.get("FILTER_ORDER", "4"))

# --- Feature output ------------------------------------------------------
FEATURES_CSV = os.environ.get("FEATURES_CSV", "backend/out/features.csv")
