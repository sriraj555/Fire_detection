import random
from .base_sensor import BaseSensor


class TemperatureSensor(BaseSensor):
    """
    Simulates an ambient temperature sensor.
    Normal range: 18–30 °C. Fire scenario: 60–120 °C.
    """

    unit = "C"

    def __init__(self, sensor_id: str, frequency: float = 2.0, simulate_fire: bool = False):
        super().__init__(sensor_id, "temperature", frequency)
        self.simulate_fire = simulate_fire

    def read(self) -> float:
        if self.simulate_fire:
            return round(random.uniform(60.0, 120.0), 2)
        return round(random.uniform(18.0, 30.0), 2)
