from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

import numpy as np
from ultralytics import YOLO


@dataclass(frozen=True)
class Detection:
    class_name: str
    confidence: float
    xyxy: tuple[float, float, float, float]

    @property
    def centroid(self) -> tuple[float, float]:
        x1, y1, x2, y2 = self.xyxy
        return (x1 + x2) / 2, (y1 + y2) / 2

    @property
    def area(self) -> float:
        x1, y1, x2, y2 = self.xyxy
        return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def _load_yolo(model_path: str) -> YOLO:
    return YOLO(model_path)


def _filter_classes(names: dict[int, str], allowed: Iterable[str]) -> set[int]:
    allowed_set = {name.lower() for name in allowed}
    return {idx for idx, name in names.items() if name.lower() in allowed_set}


class Detector:
    def __init__(self, model_path: str, allowed_classes: Iterable[str]) -> None:
        self.model = _load_yolo(model_path)
        self.allowed_ids = _filter_classes(self.model.names, allowed_classes)
        if not self.allowed_ids:
            raise ValueError(
                "No matching class names found in model. "
                "Check your class labels and allowed_classes list."
            )

    def detect(self, frame: np.ndarray) -> List[Detection]:
        results = self.model.predict(frame, verbose=False)[0]
        detections: List[Detection] = []
        for box in results.boxes:
            cls_id = int(box.cls[0].item())
            if cls_id not in self.allowed_ids:
                continue
            x1, y1, x2, y2 = (float(v) for v in box.xyxy[0].tolist())
            detections.append(
                Detection(
                    class_name=self.model.names[cls_id],
                    confidence=float(box.conf[0].item()),
                    xyxy=(x1, y1, x2, y2),
                )
            )
        return detections
