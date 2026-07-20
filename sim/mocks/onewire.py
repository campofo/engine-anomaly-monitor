"""Mock of MicroPython's builtin ``onewire`` module."""


class OneWireError(Exception):
    pass


class OneWire:
    def __init__(self, pin):
        self.pin = pin

    def scan(self):
        return [bytearray(b"\x28\x00\x00\x00\x00\x00\x00\x00")]
