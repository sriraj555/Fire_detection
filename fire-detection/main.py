"""
Entry point for the local fog + sensor simulation.

Usage:
    python main.py            # normal mode
    python main.py --fire     # simulate fire conditions
"""
import sys
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file BEFORE importing application modules
load_dotenv()

from sensors.sensor_manager import SensorManager
from fog_node.fog_node import FogNode


def main():
    simulate_fire = "--fire" in sys.argv

    print("=" * 55)
    print("  IoT Fire Detection System — Fog Computing Demo")
    print("=" * 55)
    if simulate_fire:
        print("  MODE: FIRE SIMULATION  (all sensors in alert range)")
    else:
        print("  MODE: NORMAL  (pass --fire to simulate a fire)")
    print("  Dashboard : http://127.0.0.1:5000")
    print("  Press Ctrl+C to stop")
    print("=" * 55)

    fog = FogNode(node_id="fog-node-01", dispatch_interval=5)
    manager = SensorManager(fog_callback=fog.receive, simulate_fire=simulate_fire)
    manager.start_all()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[Main] Shutting down…")
        manager.stop_all()


if __name__ == "__main__":
    main()
