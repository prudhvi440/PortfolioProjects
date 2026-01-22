from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export YOLOv8n to INT8 TFLite")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--imgsz", type=int, default=320)
    parser.add_argument("--calib", default="calib", help="Calibration images folder")
    parser.add_argument("--output", default="exports")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model = YOLO(args.model)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    model.export(
        format="tflite",
        imgsz=args.imgsz,
        int8=True,
        data=args.calib,
        half=False,
    )
    print(f"Exported TFLite INT8 model to {output_dir}")


if __name__ == "__main__":
    main()
