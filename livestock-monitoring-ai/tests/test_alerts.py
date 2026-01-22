from __future__ import annotations

from datetime import datetime

from farmvision.anomalies import AlertEngine, RollingStats
from farmvision.metrics import AnimalMetrics


def test_rolling_stats_zscore() -> None:
    stats = RollingStats(maxlen=5)
    for value in [1.0, 1.1, 0.9, 1.2, 1.0]:
        stats.add(value)
    zscore = stats.zscore(0.2)
    assert zscore < -2.0


def test_alert_engine_low_activity() -> None:
    engine = AlertEngine(window=5, zscore_threshold=1.5)
    now = datetime.utcnow()

    baseline = AnimalMetrics(track_id=1, species="goat", last_seen=now)
    baseline.total_distance = 10.0
    baseline.sample_count = 5

    for _ in range(5):
        engine.update([baseline], crowding_ratio=0.1, timestamp=now)

    low_activity = AnimalMetrics(track_id=1, species="goat", last_seen=now)
    low_activity.total_distance = 0.1
    low_activity.sample_count = 5

    alerts = engine.update([low_activity], crowding_ratio=0.1, timestamp=now)
    assert any(alert.alert_type == "low_activity" for alert in alerts)


def test_alert_engine_crowding() -> None:
    engine = AlertEngine(window=5, zscore_threshold=1.0)
    now = datetime.utcnow()
    metrics = AnimalMetrics(track_id=2, species="chicken", last_seen=now)
    metrics.total_distance = 3.0
    metrics.sample_count = 3

    for ratio in [0.2, 0.3, 0.25, 0.4, 0.35]:
        engine.update([metrics], crowding_ratio=ratio, timestamp=now)

    alerts = engine.update([metrics], crowding_ratio=1.2, timestamp=now)
    assert any(alert.alert_type == "crowding_risk" for alert in alerts)
