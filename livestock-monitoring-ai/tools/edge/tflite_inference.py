from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError as exc:
    raise SystemExit(
        "Install tflite-runtime: pip install tflite-runtime"
    ) from exc


@dataclass
class Detection:
    xyxy: Tuple[int, int, int, int]
    score: float
    class_id: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TFLite edge inference (1 FPS)")
    parser.add_argument("--model", required=True, help="TFLite model path")
    parser.add_argument("--input", required=True, help="Video file or RTSP URL")
    parser.add_argument("--threshold", type=float, default=0.35)
    return parser.parse_args()


def load_interpreter(model_path: str) -> Interpreter:
    interpreter = Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    return interpreter


def preprocess(frame: np.ndarray, size: int = 320) -> np.ndarray:
    resized = cv2.resize(frame, (size, size))
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    normalized = rgb.astype(np.float32) / 255.0
    return np.expand_dims(normalized, axis=0)


def postprocess(
    outputs: List[np.ndarray],
    threshold: float,
    frame_shape: Tuple[int, int],
) -> List[Detection]:
    boxes = outputs[0][0]
    scores = outputs[1][0]
    classes = outputs[2][0].astype(int)
    detections: List[Detection] = []
    h, w = frame_shape
    for box, score, cls in zip(boxes, scores, classes):
        if score < threshold:
            continue
        y1, x1, y2, x2 = box
        detections.append(
            Detection(
                xyxy=(int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h)),
                score=float(score),
                class_id=int(cls),
            )
        )
    return detections


def main() -> None:
    args = parse_args()
    interpreter = load_interpreter(args.model)
    input_details = interpreter.get_input_details()[0]
    output_details = interpreter.get_output_details()

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        raise SystemExit(f"Unable to open video: {args.input}")

    last_run = 0.0
    while True:
        grabbed, frame = cap.read()
        if not grabbed:
            break

        now = time.time()
        if now - last_run < 1.0:
            continue
        last_run = now

        input_tensor = preprocess(frame)
        interpreter.set_tensor(input_details["index"], input_tensor)
        interpreter.invoke()

        outputs = [interpreter.get_tensor(o["index"]) for o in output_details]
        detections = postprocess(outputs, args.threshold, frame.shape[:2])

        for det in detections:
            x1, y1, x2, y2 = det.xyxy
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.imshow("Edge Inference", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
