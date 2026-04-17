"""
In-memory store for local development.
Replaced by DynamoDB when deployed to AWS.
"""
import threading
from collections import deque

_lock = threading.Lock()

# Keep the last 1000 readings in memory
_readings: deque = deque(maxlen=1000)


def save_batch(readings: list):
    with _lock:
        _readings.extend(readings)


def get_all() -> list:
    with _lock:
        return list(_readings)


def get_alerts() -> list:
    with _lock:
        return [r for r in _readings if r.get("alert") == "FIRE_ALERT"]


def get_latest_per_sensor() -> dict:
    """Return the most recent reading for each sensor_id."""
    with _lock:
        latest = {}
        for r in _readings:
            latest[r["sensor_id"]] = r
        return latest
