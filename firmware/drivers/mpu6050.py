"""Minimal MPU6050 accelerometer driver (I2C).

Reads 3-axis acceleration in units of g. Written for MicroPython's
``machine.I2C`` but uses only generic I2C calls, so the same code runs against
the desktop simulator's mock I2C.
"""

# Register map (subset we need)
_PWR_MGMT_1 = 0x6B
_ACCEL_CONFIG = 0x1C
_ACCEL_XOUT_H = 0x3B
_WHO_AM_I = 0x75

# Full-scale range setting -> (config bits, LSB sensitivity in LSB/g)
_RANGE_TABLE = {
    2: (0x00, 16384.0),
    4: (0x08, 8192.0),
    8: (0x10, 4096.0),
    16: (0x18, 2048.0),
}


class MPU6050:
    def __init__(self, i2c, addr=0x68, accel_range_g=4):
        self.i2c = i2c
        self.addr = addr
        if accel_range_g not in _RANGE_TABLE:
            raise ValueError("accel_range_g must be one of 2, 4, 8, 16")
        cfg_bits, self._lsb_per_g = _RANGE_TABLE[accel_range_g]
        self._init_device(cfg_bits)

    def _init_device(self, cfg_bits):
        # Wake the device (clear the sleep bit in PWR_MGMT_1).
        self.i2c.writeto_mem(self.addr, _PWR_MGMT_1, bytes([0x00]))
        # Set accelerometer full-scale range.
        self.i2c.writeto_mem(self.addr, _ACCEL_CONFIG, bytes([cfg_bits]))

    def who_am_i(self):
        return self.i2c.readfrom_mem(self.addr, _WHO_AM_I, 1)[0]

    @staticmethod
    def _to_signed(high, low):
        value = (high << 8) | low
        if value >= 0x8000:
            value -= 0x10000
        return value

    def read_accel(self):
        """Return (ax, ay, az) acceleration in g."""
        raw = self.i2c.readfrom_mem(self.addr, _ACCEL_XOUT_H, 6)
        ax = self._to_signed(raw[0], raw[1]) / self._lsb_per_g
        ay = self._to_signed(raw[2], raw[3]) / self._lsb_per_g
        az = self._to_signed(raw[4], raw[5]) / self._lsb_per_g
        return ax, ay, az
