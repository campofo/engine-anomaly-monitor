"""Sensor self-test for the ESP32 engine-monitoring node.

Checks the MPU6050 (I2C) and DS18B20 (one-wire on GPIO15) independently, then
streams live readings. Run this BEFORE main.py to confirm the wiring.

    mpremote connect auto cp -r firmware/. :
    mpremote connect auto run firmware/selftest.py

Expected: WHO_AM_I = 0x68 for the MPU6050, one ROM found for the DS18B20, and
accel values near (0, 0, 1) g at rest with a sensible room/engine temperature.
"""

import time

from machine import Pin, I2C

import config
from drivers.mpu6050 import MPU6050
from drivers.ds18b20 import DS18B20


def check_mpu():
    print("\n[MPU6050]  I2C SDA=GPIO%d SCL=GPIO%d" % (config.I2C_SDA_PIN, config.I2C_SCL_PIN))
    i2c = I2C(0, scl=Pin(config.I2C_SCL_PIN), sda=Pin(config.I2C_SDA_PIN), freq=config.I2C_FREQ)
    found = i2c.scan()
    print("  I2C devices found:", [hex(a) for a in found])
    if 0x68 not in found and 0x69 not in found:
        print("  FAIL: MPU6050 not on the bus. Check SDA/SCL/VCC/GND and pull-ups.")
        return None
    mpu = MPU6050(i2c, accel_range_g=config.ACCEL_RANGE_G)
    who = mpu.who_am_i()
    print("  WHO_AM_I = 0x%02X  (expected 0x68)" % who)
    ax, ay, az = mpu.read_accel()
    print("  accel (g): x=%.3f y=%.3f z=%.3f" % (ax, ay, az))
    print("  PASS" if who in (0x68, 0x72, 0x98) else "  WARN: unexpected WHO_AM_I")
    return mpu


def check_ds18b20():
    print("\n[DS18B20]  one-wire DATA=GPIO%d (needs 4.7k pull-up to 3V3)" % config.DS18B20_PIN)
    temp = DS18B20(config.DS18B20_PIN)
    if not temp.present:
        print("  FAIL: no DS18B20 ROM found. Check DATA=GPIO%d, the 4.7k pull-up, "
              "and VDD/GND." % config.DS18B20_PIN)
        return None
    c = temp.read()
    print("  ROM found. temperature = %s C" % ("%.2f" % c if c is not None else "read error"))
    print("  PASS" if c is not None else "  WARN: ROM found but read failed")
    return temp


def main():
    print("=== Sensor self-test ===")
    mpu = check_mpu()
    temp = check_ds18b20()

    if not mpu and not temp:
        print("\nBoth sensors failed — fix wiring before continuing.")
        return

    print("\nStreaming live readings (Ctrl-C to stop)...")
    while True:
        line = []
        if mpu:
            ax, ay, az = mpu.read_accel()
            line.append("accel=(% .3f,% .3f,% .3f)g" % (ax, ay, az))
        if temp:
            c = temp.read()
            line.append("temp=%s C" % ("%.2f" % c if c is not None else "err"))
        print("  " + "   ".join(line))
        time.sleep(1)


if __name__ == "__main__":
    main()
