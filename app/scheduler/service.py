from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo


@dataclass
class ScheduleDecision:
    send_hourly_digest: bool
    send_morning_digest: bool


class DigestScheduler:
    def __init__(self, timezone: str, morning_digest_time: str, hourly_digest_start_hour: int):
        self.tz = ZoneInfo(timezone)
        self.morning_digest_time = morning_digest_time
        self.hourly_digest_start_hour = hourly_digest_start_hour

    def evaluate(self, now_utc: datetime) -> ScheduleDecision:
        now_local = now_utc.astimezone(self.tz)
        hhmm = now_local.strftime("%H:%M")
        send_morning = hhmm == self.morning_digest_time
        send_hourly = now_local.minute == 0 and now_local.hour >= self.hourly_digest_start_hour
        return ScheduleDecision(send_hourly_digest=send_hourly, send_morning_digest=send_morning)
