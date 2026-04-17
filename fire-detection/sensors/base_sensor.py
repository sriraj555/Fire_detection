import time
import threading
from datetime import datetime, timezone


class BaseSensor:
    """
    Abstract base class for all fire-detection sensors.
    Subclasses must implement read() and set self.unit.
    """

    unit = "unknown"

    def __init__(self, sensor_id: str, sensor_type: str, frequency: float = 2.0):
        """
        sensor_id  : unique identifier, e.g. "temp-01"
        sensor_type: logical type string, e.g. "temperature"
        frequency  : seconds between readings (configurable)
        """
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.frequency = frequency
        self._running = False
        self._thread = None
        self.callback = None

    def read(self):
        raise NotImplementedError("Subclasses must implement read()")

    def start(self, callback):
        """Start the sensor loop; callback receives each reading dict."""
        self.callback = callback
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _loop(self):
        while self._running:
            payload = {
                "sensor_id": self.sensor_id,
                "type": self.sensor_type,
                "value": self.read(),
                "unit": self.unit,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            if self.callback:
                self.callback(payload)
            time.sleep(self.frequency)
