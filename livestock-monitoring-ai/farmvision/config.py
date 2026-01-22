from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PipelineConfig:
    input_uri: str
    output_dir: Path
    model_path: Path
    annotate: bool = True
    jsonl_name: str = "events.jsonl"
    summary_name: str = "daily_summary.json"
    sample_rate: int = 1
    max_track_age: int = 30
    inactivity_minutes: int = 10
    baseline_minutes: int = 15
    zscore_threshold: float = 2.0

    @property
    def jsonl_path(self) -> Path:
        return self.output_dir / self.jsonl_name

    @property
    def summary_path(self) -> Path:
        return self.output_dir / self.summary_name
