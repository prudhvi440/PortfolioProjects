from __future__ import annotations

import argparse
from pathlib import Path

import cv2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sample frames for labeling")
    parser.add_argument("--input", required=True, help="Video file path")
    parser.add_argument("--output", default="dataset/raw_frames", help="Output folder")
    parser.add_argument("--every-seconds", type=int, default=5)
    parser.add_argument("--max-frames", type=int, default=500)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        raise RuntimeError(f"Unable to open video: {args.input}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    frame_interval = int(fps * args.every_seconds)
    frame_index = 0
    saved = 0

    while saved < args.max_frames:
        grabbed, frame = cap.read()
        if not grabbed:
            break
        if frame_index % frame_interval == 0:
            output_path = output_dir / f"frame_{frame_index:06d}.jpg"
            cv2.imwrite(str(output_path), frame)
            saved += 1
        frame_index += 1

    cap.release()
    print(f"Saved {saved} frames to {output_dir}")


if __name__ == "__main__":
    main()
