"""Wi-Fi connection helper with retry/backoff and reconnect support."""

import time

import network


class WiFi:
    def __init__(self, ssid, password):
        self._ssid = ssid
        self._password = password
        self._wlan = network.WLAN(network.STA_IF)

    def _reset_interface(self):
        """Bring the STA interface up cleanly and wait until it is active.

        A full down/up cycle avoids the ESP32 "Wifi Internal State Error" that
        occurs when connect() is called before the driver has fully started.
        """
        w = self._wlan
        try:
            w.active(False)
        except OSError:
            pass
        time.sleep_ms(100)
        w.active(True)
        for _ in range(30):               # wait up to ~3 s for the driver
            if w.active():
                break
            time.sleep_ms(100)

    def connect(self, timeout_s=20):
        """Connect (or return immediately if already connected).

        Returns the IP address on success; raises OSError on timeout.
        """
        w = self._wlan
        if w.isconnected():
            return w.ifconfig()[0]

        self._reset_interface()
        try:
            w.disconnect()                # clear any half-open state
        except OSError:
            pass
        time.sleep_ms(100)
        w.connect(self._ssid, self._password)

        deadline = time.ticks_add(time.ticks_ms(), timeout_s * 1000)
        while not w.isconnected():
            if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
                raise OSError("Wi-Fi connect timed out")
            time.sleep_ms(250)
        return w.ifconfig()[0]

    def is_connected(self):
        return self._wlan.isconnected()

    def ensure(self):
        """Reconnect if the link has dropped. Returns the current IP."""
        if not self._wlan.isconnected():
            return self.connect()
        return self._wlan.ifconfig()[0]
