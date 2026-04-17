import random
from .base_sensor import BaseSensor


class COSensor(BaseSensor):
    """
    Simulates a Carbon Monoxide (CO) gas sensor.
    Normal range: 0–9 ppm. Fire/danger scenario: 100–400 ppm.
    """

    unit = "ppm"

    def __init__(self, sensor_id: str, frequency: float = 3.0, simulate_fire: bool = False):
        super().__init__(sensor_id, "co_gas", frequency)
        self.simulate_fire = simulate_fire

    def read(self) -> float:
        if self.simulate_fire:
            return round(random.uniform(100.0, 400.0), 2)
        return round(random.uniform(0.0, 9.0), 2)
