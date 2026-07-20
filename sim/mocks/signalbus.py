"""Shared hand-off point between the simulator and the mock sensors.

``run_sim.py`` sets ``source`` to an ``EngineSignal``; the mock ``machine.I2C``
and ``ds18x20.DS18X20`` pull their readings from it.
"""

source = None


def set_source(engine_signal):
    global source
    source = engine_signal
