"""Mock of MicroPython's ``network`` module — always 'connected'."""

STA_IF = 0
AP_IF = 1


class WLAN:
    def __init__(self, interface_id=STA_IF):
        self._active = False

    def active(self, state=None):
        if state is None:
            return self._active
        self._active = state
        return self._active

    def isconnected(self):
        return True

    def connect(self, ssid, password):
        pass

    def ifconfig(self):
        return ("192.168.1.123", "255.255.255.0", "192.168.1.1", "8.8.8.8")
