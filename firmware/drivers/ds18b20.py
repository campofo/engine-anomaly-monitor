"""DS18B20 temperature sensor wrapper.

Thin convenience layer over MicroPython's builtin ``onewire`` and ``ds18x20``
modules. Conversion is slow (~750 ms at 12-bit), so the caller kicks off a
conversion once per window and reads the result later, avoiding a long stall in
the vibration sampling loop.
"""

import time

import onewire
import ds18x20
from machine import Pin


class DS18B20:
    def __init__(self, pin):
        self._ow = onewire.OneWire(Pin(pin))
        self._sensor = ds18x20.DS18X20(self._ow)
        roms = self._sensor.scan()
        self._rom = roms[0] if roms else None
        self._convert_started_ms = None

    @property
    def present(self):
        return self._rom is not None

    def start_conversion(self):
        """Trigger a temperature conversion on all sensors (non-blocking)."""
        if self._rom is None:
            return
        self._sensor.convert_temp()
        self._convert_started_ms = time.ticks_ms()

    def read(self):
        """Return temperature in Celsius, or None if unavailable.

        Ensures at least ~750 ms has elapsed since ``start_conversion`` so the
        reading is valid; if the conversion was never started, it starts one and
        waits.
        """
        if self._rom is None:
            return None
        if self._convert_started_ms is None:
            self.start_conversion()
        elapsed = time.ticks_diff(time.ticks_ms(), self._convert_started_ms)
        if elapsed < 750:
            time.sleep_ms(750 - elapsed)
        self._convert_started_ms = None
        try:
            return self._sensor.read_temp(self._rom)
        except Exception:
            return None
