import os
import time
import queue
import threading
import requests
from datetime import datetime, timezone

from .alert_engine import AlertEngine

# Backend URL — controls where the fog node sends its batched readings.
#
# LOCAL development : keep default as http://127.0.0.1:5000/ingest
# AWS deployment    : set the BACKEND_URL environment variable to your
#                     API Gateway Invoke URL, e.g.:
#                     https://abc123.execute-api.eu-west-1.amazonaws.com/prod/ingest
#
BACKEND_URL = os.environ.get(
    "BACKEND_URL",
    "http://127.0.0.1:5000/ingest"   # ← or replace this string directly for AWS
)


class FogNode:
    """
    Virtual fog node that:
      1. Receives raw sensor readings via receive()
      2. Enriches them with alert status (AlertEngine)
      3. Batches and dispatches them to the backend on a configurable interval
    """

    def __init__(self, node_id: str = "fog-node-01", dispatch_interval: float = 5.0):
        self.node_id = node_id
        self.dispatch_interval = dispatch_interval  # seconds between cloud dispatches
        self.buffer: queue.Queue = queue.Queue()
        self.alert_engine = AlertEngine()

        self._dispatch_thread = threading.Thread(
            target=self._dispatch_loop, daemon=True
        )
        self._dispatch_thread.start()

    # ------------------------------------------------------------------
    # Public interface called by each sensor thread
    # ------------------------------------------------------------------

    def receive(self, sensor_payload: dict):
        """Enrich reading with alert status and push to the send buffer."""
        enriched = {
            **sensor_payload,
            "fog_node": self.node_id,
            "alert": self.alert_engine.evaluate(sensor_payload),
        }
        alert_tag = "[ALERT]" if enriched["alert"] == "FIRE_ALERT" else "      "
        print(
            f"[FogNode] {alert_tag} {enriched['type']:12s} "
            f"{str(enriched['value']):>8} {enriched['unit']}"
        )
        self.buffer.put(enriched)

    # ------------------------------------------------------------------
    # Internal dispatch loop
    # ------------------------------------------------------------------

    def _dispatch_loop(self):
        while True:
            time.sleep(self.dispatch_interval)
            batch = self._drain_buffer()
            if batch:
                self._send_to_backend(batch)

    def _drain_buffer(self, max_items: int = 100) -> list:
        """Pull up to max_items messages from the queue without blocking."""
        batch = []
        try:
            while len(batch) < max_items:
                batch.append(self.buffer.get_nowait())
        except queue.Empty:
            pass
        return batch

    def _send_to_backend(self, batch: list):
        payload = {
            "fog_node": self.node_id,
            "dispatched_at": datetime.now(timezone.utc).isoformat(),
            "count": len(batch),
            "readings": batch,
        }
        try:
            resp = requests.post(BACKEND_URL, json=payload, timeout=10)
            print(
                f"[FogNode] Dispatched {len(batch):>3} readings → "
                f"HTTP {resp.status_code}"
            )
        except requests.exceptions.ConnectionError:
            print(
                f"[FogNode] Backend unreachable — {len(batch)} readings dropped. "
                "Is the Flask server running?"
            )
        except requests.exceptions.RequestException as exc:
            print(f"[FogNode] Dispatch error: {exc}")
