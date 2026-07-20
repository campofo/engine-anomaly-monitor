"""Mock of ``umqtt.simple`` — captures published messages instead of sending.

Inspect ``published`` (a list of ``(topic, payload)`` string tuples) after a run.
"""

published = []


def _to_str(value):
    if isinstance(value, (bytes, bytearray)):
        return value.decode()
    return value


def reset():
    published.clear()


class MQTTClient:
    def __init__(self, client_id, server, port=1883, user=None, password=None,
                 keepalive=0, ssl=False, ssl_params=None):
        self.client_id = _to_str(client_id)
        self.server = server
        self._last_will = None

    def set_last_will(self, topic, msg, retain=False, qos=0):
        self._last_will = (_to_str(topic), _to_str(msg))

    def connect(self, clean_session=True):
        return 0

    def publish(self, topic, msg, retain=False, qos=0):
        published.append((_to_str(topic), _to_str(msg)))

    def disconnect(self):
        pass

    def ping(self):
        pass
