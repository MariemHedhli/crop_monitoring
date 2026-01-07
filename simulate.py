import argparse
import random
import time
from datetime import datetime

import requests


def obtain_token(base_url: str, username: str, password: str) -> str:
    resp = requests.post(
        f"{base_url}/api/token/",
        json={"username": username, "password": password},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["access"]


def post_reading(base_url: str, token: str, plot_id: int, sensor_type: str, value: float, source: str):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    payload = {
        "plot": plot_id,
        "sensor_type": sensor_type,
        "value": value,
        "source": source,
    }
    resp = requests.post(f"{base_url}/api/sensor-readings/", json=payload, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser(description="Simulate sensor readings.")
    parser.add_argument("--base-url", default="http://localhost:8000", help="API base URL")
    parser.add_argument("--plot-id", type=int, required=True, help="Target plot id")
    parser.add_argument("--username", help="API username (JWT)")
    parser.add_argument("--password", help="API password (JWT)")
    parser.add_argument("--interval", type=float, default=5.0, help="Seconds between readings")
    parser.add_argument("--count", type=int, default=10, help="Number of readings to send")
    parser.add_argument("--source", default="simulator", help="Source label")
    args = parser.parse_args()

    token = None
    if args.username and args.password:
        token = obtain_token(args.base_url, args.username, args.password)

    sensors = ["moisture", "temperature", "humidity"]
    for i in range(args.count):
        sensor = random.choice(sensors)
        # Simple baseline values with occasional anomalies
        if sensor == "moisture":
            value = random.uniform(40, 70)
        elif sensor == "temperature":
            value = random.uniform(18, 30)
        else:
            value = random.uniform(45, 75)

        # Inject anomaly every 5th reading
        if i % 5 == 4:
            if sensor == "moisture":
                value = random.uniform(20, 90)
            elif sensor == "temperature":
                value = random.uniform(5, 40)
            else:
                value = random.uniform(20, 95)

        payload = post_reading(args.base_url, token, args.plot_id, sensor, round(value, 2), args.source)
        timestamp = datetime.now().isoformat(timespec="seconds")
        print(f"[{timestamp}] sent {sensor}={value:.2f} -> response keys: {list(payload.keys())}")
        time.sleep(args.interval)


if __name__ == "__main__":
    main()









