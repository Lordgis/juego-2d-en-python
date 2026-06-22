class EventBus:
    """Implementacion pequena del patron Observer.

    El controlador publica eventos importantes y otros componentes reaccionan
    sin quedar acoplados directamente a la regla que los disparo.
    """

    def __init__(self):
        self._listeners = {}

    def subscribe(self, event_name, callback):
        if event_name not in self._listeners:
            self._listeners[event_name] = []
        self._listeners[event_name].append(callback)

    def publish(self, event_name, data=None):
        for callback in self._listeners.get(event_name, []):
            callback(data)
