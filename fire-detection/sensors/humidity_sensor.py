import random
from .base_sensor import BaseSensor


class HumiditySensor(BaseSensor):
    """
    Simulates a relative-humidity sensor.
    Range: 20–80 %RH. Low humidity correlates with higher fire risk.
    """

    unit = "%RH"

    def __init__(self, sensor_id: str, frequency: float = 5.0):
        super().__init__(sensor_id, "humidity", frequency)

    def read(self) -> float:
        return round(random.uniform(20.0, 80.0), 2)
