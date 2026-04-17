import random
from .base_sensor import BaseSensor


class SmokeSensor(BaseSensor):
    """
    Simulates a particulate-matter / smoke sensor.
    Normal range: 0–50 ppm. Fire scenario: 300–900 ppm.
    """

    unit = "ppm"

    def __init__(self, sensor_id: str, frequency: float = 2.0, simulate_fire: bool = False):
        super().__init__(sensor_id, "smoke", frequency)
        self.simulate_fire = simulate_fire

    def read(self) -> float:
        if self.simulate_fire:
            return round(random.uniform(300.0, 900.0), 2)
        return round(random.uniform(0.0, 50.0), 2)
