from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

from farmvision.tracking import Track


@dataclass
class AnimalMetrics:
    track_id: int
    species: str
    last_seen: datetime
    total_distance: float = 0.0
    feeder_seconds: float = 0.0
    water_seconds: float = 0.0
    lying_seconds: float = 0.0
    sample_count: int = 0
    last_centroid: Tuple[float, float] | None = None

    @property
    def activity_level(self) -> float:
        if self.sample_count == 0:
            return 0.0
        return self.total_distance / self.sample_count

    @property
    def feeder_ratio(self) -> float:
        total = max(1.0, self.sample_count)
        return self.feeder_seconds / total

    @property
    def water_ratio(self) -> float:
        total = max(1.0, self.sample_count)
        return self.water_seconds / total


@dataclass
class MetricsState:
    animals: Dict[int, AnimalMetrics] = field(default_factory=dict)

    def update(
        self,
        tracks: List[Track],
        feeder_boxes: List[Tuple[float, float, float, float]],
        water_boxes: List[Tuple[float, float, float, float]],
        lying_boxes: List[Tuple[float, float, float, float]],
        timestamp: datetime,
    ) -> None:
        for track in tracks:
            if track.class_name.lower() not in {"goat", "chicken"}:
                continue
            metrics = self.animals.get(track.track_id)
            if metrics is None:
                metrics = AnimalMetrics(
                    track_id=track.track_id,
                    species=track.class_name.lower(),
                    last_seen=timestamp,
                )
                self.animals[track.track_id] = metrics

            metrics.sample_count += 1
            metrics.last_seen = timestamp

            if metrics.last_centroid is not None:
                metrics.total_distance += _distance(metrics.last_centroid, track.centroid)
            metrics.last_centroid = track.centroid

            if _point_in_boxes(track.centroid, feeder_boxes):
                metrics.feeder_seconds += 1
            if _point_in_boxes(track.centroid, water_boxes):
                metrics.water_seconds += 1
            if _box_overlap(track.bbox, lying_boxes):
                metrics.lying_seconds += 1

    def inactive_animals(self, now: datetime, minutes: int) -> List[int]:
        threshold = now - timedelta(minutes=minutes)
        return [
            animal_id
            for animal_id, metrics in self.animals.items()
            if metrics.last_seen < threshold
        ]


def _point_in_boxes(
    point: Tuple[float, float],
    boxes: List[Tuple[float, float, float, float]],
) -> bool:
    x, y = point
    for x1, y1, x2, y2 in boxes:
        if x1 <= x <= x2 and y1 <= y <= y2:
            return True
    return False


def _box_overlap(
    bbox: Tuple[float, float, float, float],
    boxes: List[Tuple[float, float, float, float]],
) -> bool:
    x1, y1, x2, y2 = bbox
    for bx1, by1, bx2, by2 in boxes:
        if x1 < bx2 and x2 > bx1 and y1 < by2 and y2 > by1:
            return True
    return False


def _distance(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
