"""Wi-Fi connection helper with retry/backoff and reconnect support."""

import time

import network


class WiFi:
    def __init__(self, ssid, password):
        self._ssid = ssid
        self._password = password
        self._wlan = network.WLAN(network.STA_IF)

    def connect(self, timeout_s=20):
        """Connect (or return immediately if already connected).

        Returns the IP address on success; raises OSError on timeout.
        """
        self._wlan.active(True)
        if self._wlan.isconnected():
            return self._wlan.ifconfig()[0]

        self._wlan.connect(self._ssid, self._password)
        deadline = time.ticks_add(time.ticks_ms(), timeout_s * 1000)
        while not self._wlan.isconnected():
            if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
                raise OSError("Wi-Fi connect timed out")
            time.sleep_ms(200)
        return self._wlan.ifconfig()[0]

    def is_connected(self):
        return self._wlan.isconnected()

    def ensure(self):
        """Reconnect if the link has dropped. Returns the current IP."""
        if not self._wlan.isconnected():
            return self.connect()
        return self._wlan.ifconfig()[0]
