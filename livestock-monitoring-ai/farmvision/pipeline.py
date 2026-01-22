from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import List

import cv2

from farmvision.anomalies import AlertEngine, AlertEvent
from farmvision.config import PipelineConfig
from farmvision.detection import Detection, Detector
from farmvision.io_utils import append_jsonl, write_summary
from farmvision.metrics import MetricsState
from farmvision.tracking import CentroidTracker


ALLOWED_CLASSES = [
    "goat",
    "chicken",
    "feeder",
    "waterer",
    "lying",
]


def run_pipeline(config: PipelineConfig) -> None:
    cap = cv2.VideoCapture(config.input_uri)
    if not cap.isOpened():
        raise RuntimeError(f"Unable to open video stream: {config.input_uri}")

    detector = Detector(str(config.model_path), ALLOWED_CLASSES)
    tracker = CentroidTracker(max_age=config.max_track_age)
    metrics_state = MetricsState()

    window = config.baseline_minutes * 60
    alert_engine = AlertEngine(window=window, zscore_threshold=config.zscore_threshold)

    output_writer = _init_writer(cap, config) if config.annotate else None

    frame_index = 0
    alerts_buffer = []
    while True:
        grabbed, frame = cap.read()
        if not grabbed:
            break
        frame_index += 1
        if frame_index % config.sample_rate != 0:
            continue

        timestamp = datetime.utcnow()
        detections = detector.detect(frame)
        tracked = tracker.update([d for d in detections if _is_animal(d)])

        feeder_boxes = [d.xyxy for d in detections if d.class_name.lower() == "feeder"]
        water_boxes = [d.xyxy for d in detections if d.class_name.lower() == "waterer"]
        lying_boxes = [d.xyxy for d in detections if d.class_name.lower() == "lying"]

        metrics_state.update(
            tracked,
            feeder_boxes=feeder_boxes,
            water_boxes=water_boxes,
            lying_boxes=lying_boxes,
            timestamp=timestamp,
        )

        crowding_ratio = _crowding_ratio(tracked, frame)
        alerts = alert_engine.update(
            metrics_state.animals.values(), crowding_ratio, timestamp
        )
        for animal_id in metrics_state.inactive_animals(
            now=timestamp, minutes=config.inactivity_minutes
        ):
            alerts.append(
                _build_alert(
                    \"prolonged_inactivity\",
                    animal_id,
                    \"No sightings in the last N minutes; possible welfare risk.\",
                    timestamp,
                )
            )
        alerts_buffer.extend(alerts)

        for alert in alerts:
            append_jsonl(
                config.jsonl_path,
                {
                    "timestamp": alert.timestamp.isoformat(),
                    "alert_type": alert.alert_type,
                    "animal_id": alert.animal_id,
                    "message": alert.message,
                },
            )

        if config.annotate and output_writer is not None:
            annotated = _annotate_frame(frame, detections, tracked, alerts)
            output_writer.write(annotated)

    cap.release()
    if output_writer is not None:
        output_writer.release()

    write_summary(
        config.summary_path,
        metrics_state.animals.values(),
        alerts_buffer,
        datetime.utcnow(),
    )


def _is_animal(detection: Detection) -> bool:
    return detection.class_name.lower() in {"goat", "chicken"}


def _init_writer(cap: cv2.VideoCapture, config: PipelineConfig) -> cv2.VideoWriter:
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    output_path = config.output_dir / "annotated.mp4"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    return cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))


def _annotate_frame(
    frame,
    detections: List[Detection],
    tracks,
    alerts,
):
    for detection in detections:
        x1, y1, x2, y2 = map(int, detection.xyxy)
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            frame,
            f"{detection.class_name} {detection.confidence:.2f}",
            (x1, max(0, y1 - 5)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            1,
        )

    for track in tracks:
        x1, y1, x2, y2 = map(int, track.bbox)
        cv2.putText(
            frame,
            f"ID {track.track_id}",
            (x1, y2 + 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 0, 0),
            1,
        )

    if alerts:
        cv2.putText(
            frame,
            f"Alerts: {len(alerts)}",
            (10, 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2,
        )

    return frame


def _crowding_ratio(tracks, frame) -> float:
    area = float(frame.shape[0] * frame.shape[1])
    capacity = max(1.0, area / 50000.0)
    return len(tracks) / capacity


def _build_alert(
    alert_type: str, animal_id: int | None, message: str, timestamp: datetime
) -> AlertEvent:
    return AlertEvent(
        alert_type=alert_type,
        animal_id=animal_id,
        message=message,
        timestamp=timestamp,
    )
