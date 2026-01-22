from __future__ import annotations

import argparse
from pathlib import Path

from farmvision.config import PipelineConfig
from farmvision.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="FarmVision India pipeline")
    parser.add_argument("--input", required=True, help="Video file path or RTSP URL")
    parser.add_argument(
        "--model",
        required=True,
        help="Path to YOLO weights (custom goat/chicken/feeder/waterer/lying)",
    )
    parser.add_argument("--output", default="outputs", help="Output directory")
    parser.add_argument("--no-annotate", action="store_true", help="Disable video")
    parser.add_argument("--sample-rate", type=int, default=1, help="Process every Nth frame")
    parser.add_argument(
        "--baseline-minutes", type=int, default=15, help="Baseline window minutes"
    )
    parser.add_argument(
        "--zscore-threshold", type=float, default=2.0, help="Alert z-score threshold"
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = PipelineConfig(
        input_uri=args.input,
        output_dir=Path(args.output),
        model_path=Path(args.model),
        annotate=not args.no_annotate,
        sample_rate=max(1, args.sample_rate),
        baseline_minutes=max(1, args.baseline_minutes),
        zscore_threshold=max(0.1, args.zscore_threshold),
    )
    run_pipeline(config)


if __name__ == "__main__":
    main()
