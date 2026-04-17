from .temperature_sensor import TemperatureSensor
from .smoke_sensor import SmokeSensor
from .co_sensor import COSensor
from .flame_sensor import FlameSensor
from .humidity_sensor import HumiditySensor


class SensorManager:
    """
    Creates and manages all 5 sensors.
    simulate_fire=True drives all sensors into alert-range values.
    """

    def __init__(self, fog_callback, simulate_fire: bool = False):
        self.fog_callback = fog_callback
        self.sensors = [
            TemperatureSensor("temp-01",  frequency=2.0, simulate_fire=simulate_fire),
            SmokeSensor      ("smoke-01", frequency=2.0, simulate_fire=simulate_fire),
            COSensor         ("co-01",    frequency=3.0, simulate_fire=simulate_fire),
            FlameSensor      ("flame-01", frequency=1.0, simulate_fire=simulate_fire),
            HumiditySensor   ("humid-01", frequency=5.0),
        ]

    def start_all(self):
        for sensor in self.sensors:
            sensor.start(self.fog_callback)
        print(f"[SensorManager] {len(self.sensors)} sensors started")

    def stop_all(self):
        for sensor in self.sensors:
            sensor.stop()
        print("[SensorManager] All sensors stopped")
