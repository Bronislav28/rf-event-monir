from datetime import datetime, timezone

from app.scheduler.service import DigestScheduler


def test_scheduler_flags_morning_and_hourly() -> None:
    scheduler = DigestScheduler("Europe/Moscow", "06:30", 7)

    morning_utc = datetime(2026, 1, 1, 3, 30, tzinfo=timezone.utc)  # 06:30 MSK
    d1 = scheduler.evaluate(morning_utc)
    assert d1.send_morning_digest is True
    assert d1.send_hourly_digest is False

    hourly_utc = datetime(2026, 1, 1, 4, 0, tzinfo=timezone.utc)  # 07:00 MSK
    d2 = scheduler.evaluate(hourly_utc)
    assert d2.send_hourly_digest is True
