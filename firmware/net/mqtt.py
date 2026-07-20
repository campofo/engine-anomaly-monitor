"""MQTT publisher built on ``umqtt.simple``.

Wraps connection, JSON publishing, a retained Last-Will (so the broker marks the
device offline if it drops), and reconnect-on-failure so the acquisition loop can
survive transient network problems.
"""

import json
import time

from umqtt.simple import MQTTClient


class MqttPublisher:
    def __init__(self, client_id, host, port=1883, user=None, password=None,
                 keepalive=30, status_topic=None):
        self._args = dict(client_id=client_id, server=host, port=port,
                          user=user, password=password, keepalive=keepalive)
        self._status_topic = status_topic
        self._client = None

    def _new_client(self):
        client = MQTTClient(**self._args)
        if self._status_topic:
            # Last-Will: broker publishes this (retained) if we disconnect ungracefully.
            client.set_last_will(self._status_topic, b"offline", retain=True)
        return client

    def connect(self, retries=5):
        last_err = None
        for attempt in range(retries):
            try:
                self._client = self._new_client()
                self._client.connect()
                if self._status_topic:
                    self._client.publish(self._status_topic, b"online", retain=True)
                return
            except Exception as err:  # OSError, etc.
                last_err = err
                self._client = None
                time.sleep_ms(500 * (attempt + 1))  # linear backoff
        raise OSError("MQTT connect failed: %s" % last_err)

    def publish_json(self, topic, payload):
        """Publish a dict as JSON. Reconnects once on failure, then retries."""
        message = json.dumps(payload)
        try:
            if self._client is None:
                self.connect()
            self._client.publish(topic, message)
        except Exception:
            # One reconnect + retry; let a second failure propagate to the caller.
            self.connect()
            self._client.publish(topic, message)

    def close(self):
        if self._client is None:
            return
        try:
            if self._status_topic:
                self._client.publish(self._status_topic, b"offline", retain=True)
            self._client.disconnect()
        except Exception:
            pass
        finally:
            self._client = None
