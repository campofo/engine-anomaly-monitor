"""Mock of MicroPython's builtin ``ds18x20`` module.

Returns temperature from the active fake signal so ``drivers.ds18b20`` runs
unmodified.
"""

import signalbus


class DS18X20:
    def __init__(self, onewire):
        self._ow = onewire

    def scan(self):
        return [bytearray(b"\x28\x00\x00\x00\x00\x00\x00\x00")]

    def convert_temp(self):
        pass

    def read_temp(self, rom):
        if signalbus.source is not None:
            return signalbus.source.temperature()
        return 25.0
