"""Mock of MicroPython's ``machine`` module for desktop testing.

Provides ``Pin`` and ``I2C``. The I2C mock answers MPU6050 register reads with
bytes derived from the active fake signal, so the real ``drivers.mpu6050`` code
runs unmodified.
"""

import signalbus

# Must match the MPU6050 default full-scale range used in the simulator (±4g).
_LSB_PER_G = 8192.0


def _encode_int16(value_g):
    raw = int(value_g * _LSB_PER_G)
    raw = max(-32768, min(32767, raw))
    if raw < 0:
        raw += 0x10000
    return (raw >> 8) & 0xFF, raw & 0xFF


class Pin:
    IN = 0
    OUT = 1

    def __init__(self, *args, **kwargs):
        pass


class I2C:
    def __init__(self, *args, **kwargs):
        pass

    def scan(self):
        return [0x68]

    def writeto_mem(self, addr, reg, data):
        pass  # config writes are no-ops in the mock

    def readfrom_mem(self, addr, reg, nbytes):
        if reg == 0x75:  # WHO_AM_I
            return bytes([0x68])
        if reg == 0x3B:  # ACCEL_XOUT_H .. 6 bytes
            if signalbus.source is not None:
                ax, ay, az = signalbus.source.next_accel()
            else:
                ax, ay, az = 0.0, 0.0, 1.0
            xh, xl = _encode_int16(ax)
            yh, yl = _encode_int16(ay)
            zh, zl = _encode_int16(az)
            return bytes([xh, xl, yh, yl, zh, zl])
        return bytes(nbytes)
