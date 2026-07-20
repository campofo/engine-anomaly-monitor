"""Runs automatically on power-up (MicroPython convention).

Brings up Wi-Fi and syncs the clock via NTP so telemetry timestamps are real
epoch values, then hands off to main.py.
"""

import time

import config
from net.wifi import WiFi

wifi = WiFi(config.WIFI_SSID, config.WIFI_PASSWORD)

try:
    ip = wifi.connect()
    print("Wi-Fi connected, IP:", ip)
    try:
        import ntptime
        ntptime.settime()
        print("Clock synced via NTP")
    except Exception as err:
        print("NTP sync failed (timestamps may be relative):", err)
except Exception as err:
    print("Wi-Fi connect failed at boot:", err)

# Expose the shared Wi-Fi handle to main.py.
_wifi = wifi
