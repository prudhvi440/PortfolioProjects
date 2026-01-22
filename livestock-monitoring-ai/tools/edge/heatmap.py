from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, List, Tuple

import numpy as np


@dataclass
class TrackPoint:
    timestamp_sec: float
    point: Tuple[float, float]


class HeatmapTracker:
    def __init__(self, width: int, height: int, hours: float = 1.0) -> None:
        self.width = width
        self.height = height
        self.window_sec = hours * 3600
        self.points: Deque[TrackPoint] = deque()

    def add_point(self, timestamp_sec: float, point: Tuple[float, float]) -> None:
        self.points.append(TrackPoint(timestamp_sec=timestamp_sec, point=point))
        self._trim(timestamp_sec)

    def _trim(self, now_sec: float) -> None:
        while self.points and now_sec - self.points[0].timestamp_sec > self.window_sec:
            self.points.popleft()

    def render(self, bins: int = 32) -> np.ndarray:
        heatmap = np.zeros((bins, bins), dtype=np.float32)
        for item in self.points:
            x, y = item.point
            col = min(bins - 1, max(0, int((x / self.width) * bins)))
            row = min(bins - 1, max(0, int((y / self.height) * bins)))
            heatmap[row, col] += 1.0
        if heatmap.max() > 0:
            heatmap = heatmap / heatmap.max()
        return heatmap


def build_heatmap(
    centers: List[Tuple[float, float]],
    width: int,
    height: int,
    bins: int = 32,
) -> np.ndarray:
    tracker = HeatmapTracker(width=width, height=height, hours=1.0)
    for index, point in enumerate(centers):
        tracker.add_point(timestamp_sec=float(index), point=point)
    return tracker.render(bins=bins)
