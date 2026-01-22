from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Deque, Dict, Iterable, List

import math
from collections import deque

from farmvision.metrics import AnimalMetrics


@dataclass(frozen=True)
class AlertEvent:
    alert_type: str
    animal_id: int | None
    message: str
    timestamp: datetime


class RollingStats:
    def __init__(self, maxlen: int) -> None:
        self.values: Deque[float] = deque(maxlen=maxlen)

    def add(self, value: float) -> None:
        self.values.append(value)

    def mean(self) -> float:
        if not self.values:
            return 0.0
        return sum(self.values) / len(self.values)

    def std(self) -> float:
        if len(self.values) < 2:
            return 0.0
        mean = self.mean()
        variance = sum((v - mean) ** 2 for v in self.values) / (len(self.values) - 1)
        return math.sqrt(variance)

    def zscore(self, value: float) -> float:
        std = self.std()
        if std == 0.0:
            return 0.0
        return (value - self.mean()) / std


class AlertEngine:
    def __init__(self, window: int, zscore_threshold: float) -> None:
        self.window = window
        self.zscore_threshold = zscore_threshold
        self.activity_stats: Dict[int, RollingStats] = {}
        self.feeder_stats: Dict[int, RollingStats] = {}
        self.water_stats: Dict[int, RollingStats] = {}
        self.crowding_stats: RollingStats = RollingStats(window)

    def update(
        self,
        metrics: Iterable[AnimalMetrics],
        crowding_ratio: float,
        timestamp: datetime,
    ) -> List[AlertEvent]:
        alerts: List[AlertEvent] = []

        self.crowding_stats.add(crowding_ratio)
        if self.crowding_stats.zscore(crowding_ratio) > self.zscore_threshold:
            alerts.append(
                AlertEvent(
                    alert_type="crowding_risk",
                    animal_id=None,
                    message=f"Crowding spike detected (ratio={crowding_ratio:.2f}).",
                    timestamp=timestamp,
                )
            )

        for animal in metrics:
            activity_stats = self.activity_stats.setdefault(
                animal.track_id, RollingStats(self.window)
            )
            feeder_stats = self.feeder_stats.setdefault(
                animal.track_id, RollingStats(self.window)
            )
            water_stats = self.water_stats.setdefault(
                animal.track_id, RollingStats(self.window)
            )

            activity_stats.add(animal.activity_level)
            feeder_stats.add(animal.feeder_ratio)
            water_stats.add(animal.water_ratio)

            if activity_stats.zscore(animal.activity_level) < -self.zscore_threshold:
                alerts.append(
                    AlertEvent(
                        alert_type="low_activity",
                        animal_id=animal.track_id,
                        message=(
                            "Activity dropped vs baseline; potential illness risk."
                        ),
                        timestamp=timestamp,
                    )
                )

            if feeder_stats.zscore(animal.feeder_ratio) < -self.zscore_threshold:
                alerts.append(
                    AlertEvent(
                        alert_type="low_feed_intake",
                        animal_id=animal.track_id,
                        message="Feeding time below baseline.",
                        timestamp=timestamp,
                    )
                )

            if water_stats.zscore(animal.water_ratio) < -self.zscore_threshold:
                alerts.append(
                    AlertEvent(
                        alert_type="low_water_intake",
                        animal_id=animal.track_id,
                        message="Watering time below baseline.",
                        timestamp=timestamp,
                    )
                )

        return alerts
