from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

import json

from farmvision.anomalies import AlertEvent
from farmvision.metrics import AnimalMetrics


@dataclass
class DailySummary:
    date: str
    total_animals: int
    avg_activity: float
    avg_feeder_ratio: float
    avg_water_ratio: float
    alerts: List[dict]


def append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload) + "\n")


def write_summary(
    path: Path,
    metrics: Iterable[AnimalMetrics],
    alerts: Iterable[AlertEvent],
    timestamp: datetime,
) -> None:
    metrics_list = list(metrics)
    total = len(metrics_list)
    if total == 0:
        summary = DailySummary(
            date=timestamp.date().isoformat(),
            total_animals=0,
            avg_activity=0.0,
            avg_feeder_ratio=0.0,
            avg_water_ratio=0.0,
            alerts=[asdict(alert) for alert in alerts],
        )
    else:
        summary = DailySummary(
            date=timestamp.date().isoformat(),
            total_animals=total,
            avg_activity=sum(m.activity_level for m in metrics_list) / total,
            avg_feeder_ratio=sum(m.feeder_ratio for m in metrics_list) / total,
            avg_water_ratio=sum(m.water_ratio for m in metrics_list) / total,
            alerts=[asdict(alert) for alert in alerts],
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(asdict(summary), handle, indent=2)
