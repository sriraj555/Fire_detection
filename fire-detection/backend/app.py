"""
Flask backend — serves as both the REST ingest endpoint and the live dashboard.

Local  : http://127.0.0.1:5000
AWS    : replace store.py calls with DynamoDB (see lambda_processor.py)
"""
import random
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template
from . import store

app = Flask(__name__)


# ------------------------------------------------------------------
# Ingest endpoint — called by the fog node
# ------------------------------------------------------------------

@app.post("/ingest")
def ingest():
    data = request.get_json(force=True, silent=True)
    if not data or "readings" not in data:
        return jsonify({"error": "invalid payload"}), 400

    store.save_batch(data["readings"])
    return jsonify({"saved": len(data["readings"])}), 200


# ------------------------------------------------------------------
# REST API — consumed by the dashboard JS
# ------------------------------------------------------------------

@app.get("/api/readings")
def api_readings():
    return jsonify(store.get_all())


@app.get("/api/alerts")
def api_alerts():
    return jsonify(store.get_alerts())


@app.get("/api/latest")
def api_latest():
    return jsonify(store.get_latest_per_sensor())


# ------------------------------------------------------------------
# Fire simulation endpoint — inject fake fire readings directly
# ------------------------------------------------------------------

FIRE_RANGES = {
    "temperature": (60.0, 120.0, "C"),
    "smoke":       (300.0, 900.0, "ppm"),
    "co_gas":      (100.0, 400.0, "ppm"),
    "flame":       (1, 1,         "bool"),
    "humidity":    (10.0, 25.0,   "%RH"),
}

@app.post("/simulate/fire")
def simulate_fire():
    """Inject one batch of fire-range readings directly into the store.
    Useful after deployment — no need to rerun main.py --fire locally.
    Call from browser: fetch('/simulate/fire', {method:'POST'})
    Or curl: curl -X POST http://<your-host>/simulate/fire
    """
    ts = datetime.now(timezone.utc).isoformat()
    readings = []
    for sensor_type, (lo, hi, unit) in FIRE_RANGES.items():
        value = round(random.uniform(lo, hi), 2) if lo != hi else lo
        readings.append({
            "sensor_id": f"{sensor_type[:5]}-01",
            "type":      sensor_type,
            "value":     value,
            "unit":      unit,
            "timestamp": ts,
            "fog_node":  "simulate-endpoint",
            "alert":     "FIRE_ALERT",
        })
    store.save_batch(readings)
    return jsonify({"simulated": len(readings), "mode": "FIRE_ALERT"}), 200


@app.post("/simulate/normal")
def simulate_normal():
    """Inject normal-range readings to clear the fire state."""
    NORMAL_RANGES = {
        "temperature": (18.0, 30.0,  "C"),
        "smoke":       (0.0,  50.0,  "ppm"),
        "co_gas":      (0.0,  9.0,   "ppm"),
        "flame":       (0,    0,     "bool"),
        "humidity":    (40.0, 70.0,  "%RH"),
    }
    ts = datetime.now(timezone.utc).isoformat()
    readings = []
    for sensor_type, (lo, hi, unit) in NORMAL_RANGES.items():
        value = round(random.uniform(lo, hi), 2) if lo != hi else lo
        readings.append({
            "sensor_id": f"{sensor_type[:5]}-01",
            "type":      sensor_type,
            "value":     value,
            "unit":      unit,
            "timestamp": ts,
            "fog_node":  "simulate-endpoint",
            "alert":     "NORMAL",
        })
    store.save_batch(readings)
    return jsonify({"simulated": len(readings), "mode": "NORMAL"}), 200


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------

@app.get("/")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
