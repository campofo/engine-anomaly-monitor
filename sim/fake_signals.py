"""Synthetic engine vibration + temperature generator.

Feeds the mock sensors so the firmware can run on a desktop with no hardware.
Two modes:

* ``normal``   — steady low-amplitude vibration + baseline temperature.
* ``abnormal`` — raised amplitude, an injected harmonic, and elevated
  temperature, to demonstrate the kind of deviation the Phase-3 anomaly model
  will catch.
"""

import math
import random


class EngineSignal:
    def __init__(self, mode="normal", sample_rate_hz=50, rpm=800, seed=None):
        self.mode = mode
        self.sample_rate_hz = sample_rate_hz
        self.rpm = rpm
        self._t = 0.0
        self._dt = 1.0 / sample_rate_hz
        self._rng = random.Random(seed)

        # Firing frequency for a 4-cylinder 4-stroke engine at this rpm (Hz).
        self._f0 = (rpm / 60.0) * 2.0

        if mode == "abnormal":
            self._amp = 0.45          # g, elevated vibration
            self._harmonic = 0.30     # g, extra harmonic content
            self._noise = 0.08
            self._temp_base = 104.0   # deg C, running hot
        else:  # normal
            self._amp = 0.12
            self._harmonic = 0.0
            self._noise = 0.03
            self._temp_base = 82.0

    def next_accel(self):
        """Return (ax, ay, az) in g for the next sample instant."""
        w = 2.0 * math.pi * self._f0 * self._t
        base = self._amp * math.sin(w)
        harm = self._harmonic * math.sin(2.0 * w)

        def noisy(center):
            return center + self._rng.uniform(-self._noise, self._noise)

        ax = noisy(base)
        ay = noisy(0.6 * base + harm)
        az = noisy(1.0 + 0.5 * base)  # ~1 g gravity on Z plus vibration
        self._t += self._dt
        return ax, ay, az

    def temperature(self):
        """Return a plausible temperature (deg C) with small drift."""
        return self._temp_base + self._rng.uniform(-0.5, 0.5)
