from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import math

from farmvision.detection import Detection


@dataclass
class Track:
    track_id: int
    class_name: str
    bbox: tuple[float, float, float, float]
    centroid: tuple[float, float]
    age: int = 0
    hits: int = 0


class CentroidTracker:
    def __init__(self, max_age: int = 30, max_distance: float = 80.0) -> None:
        self.max_age = max_age
        self.max_distance = max_distance
        self._next_id = 1
        self._tracks: Dict[int, Track] = {}

    @property
    def tracks(self) -> List[Track]:
        return list(self._tracks.values())

    def update(self, detections: List[Detection]) -> List[Track]:
        assigned: Dict[int, int] = {}
        unmatched_tracks = set(self._tracks.keys())

        for det_index, detection in enumerate(detections):
            best_id: int | None = None
            best_dist = self.max_distance
            for track_id in list(unmatched_tracks):
                track = self._tracks[track_id]
                if track.class_name.lower() != detection.class_name.lower():
                    continue
                dist = _euclidean(track.centroid, detection.centroid)
                if dist < best_dist:
                    best_dist = dist
                    best_id = track_id
            if best_id is not None:
                assigned[det_index] = best_id
                unmatched_tracks.remove(best_id)

        for det_index, track_id in assigned.items():
            detection = detections[det_index]
            track = self._tracks[track_id]
            track.bbox = detection.xyxy
            track.centroid = detection.centroid
            track.age = 0
            track.hits += 1

        for det_index, detection in enumerate(detections):
            if det_index in assigned:
                continue
            track_id = self._next_id
            self._next_id += 1
            self._tracks[track_id] = Track(
                track_id=track_id,
                class_name=detection.class_name,
                bbox=detection.xyxy,
                centroid=detection.centroid,
                age=0,
                hits=1,
            )

        expired = []
        for track_id, track in self._tracks.items():
            if track_id in assigned.values():
                continue
            track.age += 1
            if track.age > self.max_age:
                expired.append(track_id)

        for track_id in expired:
            self._tracks.pop(track_id, None)

        return self.tracks


def _euclidean(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])
