# Fire-detection thresholds per sensor type
THRESHOLDS = {
    "temperature": 55.0,   # °C  — above 55 considered dangerous
    "smoke":       200.0,  # ppm — above 200 considered dangerous
    "co_gas":      50.0,   # ppm — above 50 considered dangerous
    "flame":       1,      # 1 = flame detected
    "humidity":    None,   # tracked but not individually alerted
}


class AlertEngine:
    """
    Evaluates a single sensor reading against known fire thresholds.
    Returns "FIRE_ALERT" or "NORMAL".
    """

    def evaluate(self, payload: dict) -> str:
        sensor_type = payload.get("type")
        value = payload.get("value")
        threshold = THRESHOLDS.get(sensor_type)

        if threshold is not None and value >= threshold:
            return "FIRE_ALERT"
        return "NORMAL"
