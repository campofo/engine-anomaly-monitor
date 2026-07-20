"""Configuration used by the desktop simulator (injected as ``config``).

Mirrors ``firmware/config.example.py`` with harmless placeholder values so the
firmware runs without a real ``firmware/config.py``.
"""

DEVICE_ID = "esp32-engine-sim"

WIFI_SSID = "sim-ssid"
WIFI_PASSWORD = "sim-pass"

MQTT_HOST = "127.0.0.1"
MQTT_PORT = 1883
MQTT_USER = None
MQTT_PASSWORD = None
MQTT_KEEPALIVE = 30

SAMPLE_RATE_HZ = 50
WINDOW_SIZE = 128
ACCEL_RANGE_G = 4

ENGINE_STATE = "idle"
TEST_CONDITION = "normal"

I2C_SDA_PIN = 21
I2C_SCL_PIN = 22
I2C_FREQ = 400_000
DS18B20_PIN = 4
