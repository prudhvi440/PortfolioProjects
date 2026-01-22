from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List


@dataclass
class WeightSample:
    animal_id: str
    recorded_at: datetime
    weight_kg: float


@dataclass
class FeedingPlan:
    start_time: datetime
    portion_kg: float


def schedule_feeding(
    samples: List[WeightSample],
    target_daily_gain_kg: float,
    feed_per_gain_ratio: float = 6.0,
    feedings_per_day: int = 3,
) -> List[FeedingPlan]:
    """
    Simple scheduler:
    - estimate average daily gain
    - if below target, increase feed portions proportionally
    """
    if not samples:
        return []

    samples_sorted = sorted(samples, key=lambda s: s.recorded_at)
    first, last = samples_sorted[0], samples_sorted[-1]
    days = max(1.0, (last.recorded_at - first.recorded_at).days)
    avg_gain = (last.weight_kg - first.weight_kg) / days

    gain_gap = target_daily_gain_kg - avg_gain
    feed_adjustment = max(0.0, gain_gap * feed_per_gain_ratio)

    daily_feed_kg = max(0.0, target_daily_gain_kg * feed_per_gain_ratio)
    per_feed_kg = (daily_feed_kg + feed_adjustment) / feedings_per_day

    start = datetime.combine(datetime.utcnow().date(), datetime.min.time())
    intervals = [
        start + timedelta(hours=6),
        start + timedelta(hours=12),
        start + timedelta(hours=18),
    ]

    return [
        FeedingPlan(start_time=slot, portion_kg=per_feed_kg) for slot in intervals
    ]
