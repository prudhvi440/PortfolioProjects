from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Iterable

import paho.mqtt.client as mqtt


@dataclass
class TempReading:
    sensor_id: str
    temperature_c: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Auto-trigger cooling misters")
    parser.add_argument("--broker", default="localhost")
    parser.add_argument("--topic", default="farm/temperature")
    parser.add_argument("--threshold", type=float, default=30.0)
    parser.add_argument("--relay-topic", default="farm/relays/cooling_misters")
    parser.add_argument("--alert-topic", default="farm/alerts/high_priority")
    return parser.parse_args()


def average_temp(readings: Iterable[TempReading]) -> float:
    values = [reading.temperature_c for reading in readings]
    if not values:
        return 0.0
    return sum(values) / len(values)


def main() -> None:
    args = parse_args()
    client = mqtt.Client()
    client.connect(args.broker)

    buffer: list[TempReading] = []

    def on_message(_client, _userdata, msg):
        payload = json.loads(msg.payload.decode("utf-8"))
        buffer.append(
            TempReading(
                sensor_id=payload["sensor_id"],
                temperature_c=float(payload["temperature_c"]),
            )
        )
        if len(buffer) >= 5:
            avg = average_temp(buffer)
            buffer.clear()
            if avg >= args.threshold:
                client.publish(args.relay_topic, json.dumps({"state": "on"}))
                client.publish(
                    args.alert_topic,
                    json.dumps(
                        {
                            "priority": "high",
                            "message": "Cooling misters activated",
                            "avg_temp": avg,
                        }
                    ),
                )

    client.subscribe(args.topic)
    client.on_message = on_message
    client.loop_forever()


if __name__ == "__main__":
    main()
