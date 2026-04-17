import random
from .base_sensor import BaseSensor


class FlameSensor(BaseSensor):
    """
    Simulates an IR flame detection sensor.
    Returns 1 (flame detected) or 0 (no flame).
    In normal mode a rare false-positive (2%) is included for realism.
    """

    unit = "bool"

    def __init__(self, sensor_id: str, frequency: float = 1.0, simulate_fire: bool = False):
        super().__init__(sensor_id, "flame", frequency)
        self.simulate_fire = simulate_fire

    def read(self) -> int:
        if self.simulate_fire:
            return 1
        # 2 % chance of a spurious trigger in normal conditions
        return random.choices([0, 1], weights=[98, 2])[0]
