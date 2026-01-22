from __future__ import annotations

import argparse
from typing import Dict

import cv2
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="YOLOv8 cattle counter")
    parser.add_argument("--input", required=True, help="Video file or RTSP URL")
    parser.add_argument("--model", default="yolov8n.pt", help="YOLOv8 model path")
    parser.add_argument("--class-name", default="cow", help="Class name to count")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model = YOLO(args.model)
    target = args.class_name.lower()
    class_ids: Dict[int, str] = model.names
    allowed = {idx for idx, name in class_ids.items() if name.lower() == target}
    if not allowed:
        raise SystemExit(f"Class '{args.class_name}' not found in model labels.")

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        raise SystemExit(f"Unable to open video: {args.input}")

    while True:
        grabbed, frame = cap.read()
        if not grabbed:
            break
        results = model.predict(frame, verbose=False)[0]
        count = 0
        for box in results.boxes:
            cls_id = int(box.cls[0].item())
            if cls_id in allowed:
                count += 1
        cv2.putText(
            frame,
            f"Cattle count: {count}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            2,
        )
        cv2.imshow("FarmVision Cattle Count", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
