"""Application entry point.

Wires up the sensors, MQTT publisher, and acquisition loop, then runs forever.
Any unexpected error restarts the loop after re-ensuring Wi-Fi, so a transient
fault does not permanently stop monitoring.
"""

import time

from machine import Pin, I2C

import config
from drivers.mpu6050 import MPU6050
from drivers.ds18b20 import DS18B20
from net.wifi import WiFi
from net.mqtt import MqttPublisher
from acquisition import Acquisition


def build():
    i2c = I2C(0, scl=Pin(config.I2C_SCL_PIN), sda=Pin(config.I2C_SDA_PIN),
              freq=config.I2C_FREQ)
    accel = MPU6050(i2c, accel_range_g=config.ACCEL_RANGE_G)
    temp = DS18B20(config.DS18B20_PIN)

    status_topic = "engine/%s/status" % config.DEVICE_ID
    publisher = MqttPublisher(
        client_id=config.DEVICE_ID,
        host=config.MQTT_HOST,
        port=config.MQTT_PORT,
        user=config.MQTT_USER,
        password=config.MQTT_PASSWORD,
        keepalive=config.MQTT_KEEPALIVE,
        status_topic=status_topic,
    )
    publisher.connect()
    return Acquisition(accel, temp, publisher, config)


def run():
    wifi = WiFi(config.WIFI_SSID, config.WIFI_PASSWORD)
    while True:
        try:
            wifi.ensure()
            acq = build()
            print("Acquisition started for", config.DEVICE_ID)
            acq.run_forever()
        except Exception as err:
            print("Loop error, restarting in 5s:", err)
            time.sleep(5)


if __name__ == "__main__":
    run()
