"""Device configuration template.

Copy this file to ``config.py`` and fill in your real credentials:

    cp firmware/config.example.py firmware/config.py

``config.py`` is gitignored so secrets never get committed.
"""

# --- Identity -------------------------------------------------------------
DEVICE_ID = "esp32-engine-01"

# --- Wi-Fi ----------------------------------------------------------------
WIFI_SSID = "your-wifi-ssid"
WIFI_PASSWORD = "your-wifi-password"

# --- MQTT broker ----------------------------------------------------------
MQTT_HOST = "192.168.1.10"   # broker IP / hostname (e.g. a Mosquitto server)
MQTT_PORT = 1883
MQTT_USER = None             # or "username"
MQTT_PASSWORD = None         # or "password"
MQTT_KEEPALIVE = 30          # seconds

# --- Sampling -------------------------------------------------------------
SAMPLE_RATE_HZ = 50          # vibration sampling rate
WINDOW_SIZE = 128            # samples per published window (per axis)
ACCEL_RANGE_G = 4            # MPU6050 full-scale accel range: 2, 4, 8, or 16

# --- Operating context (labels attached to each message) ------------------
ENGINE_STATE = "idle"        # idle | rev | off
TEST_CONDITION = "normal"    # free-form label for the current test run

# --- Pins -----------------------------------------------------------------
I2C_SDA_PIN = 21             # MPU6050 SDA
I2C_SCL_PIN = 22             # MPU6050 SCL
I2C_FREQ = 400_000
DS18B20_PIN = 15             # DS18B20 data (OneWire), wired to D15 / GPIO15
