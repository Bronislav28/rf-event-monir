from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.config.settings import AppSettings
from app.deduplication.service import Deduplicator
from app.filtering.rules import EventFilter
from app.ingestion.collector import EventCollector
from app.normalization.normalizer import EventNormalizer
from app.notifications.digests import DigestBuilder
from app.notifications.telegram import TelegramNotifier
from app.scoring.priority import PriorityScorer
from app.scheduler.service import DigestScheduler
from app.sources.placeholders import (
    ExperimentalNoiseSource,
    FinancialMediaSource,
    OfficialDisclosureSource,
)
from app.storage.sqlite_store import SQLiteEventStore

logger = logging.getLogger(__name__)


class MonitoringPipeline:
    def __init__(self, settings: AppSettings):
        self.settings = settings
        self.collector = EventCollector(
            [OfficialDisclosureSource(), FinancialMediaSource(), ExperimentalNoiseSource()]
        )
        self.normalizer = EventNormalizer(settings.watchlist, settings.timezone)
        self.filter = EventFilter(settings.watchlist)
        self.scorer = PriorityScorer()
        self.deduplicator = Deduplicator()
        self.store = SQLiteEventStore(settings.db_path)
        self.notifier = TelegramNotifier(settings.telegram_bot_token, settings.telegram_chat_id)
        self.digest_builder = DigestBuilder()
        self.scheduler = DigestScheduler(
            settings.timezone,
            settings.morning_digest_time,
            settings.hourly_digest_start_hour,
        )

    def run_once(self) -> None:
        for tier, raw in self.collector.collect():
            event = self.normalizer.normalize(raw, source_tier=tier)
            event = self.scorer.score(event)
            event = self.deduplicator.assign(event)

            if not self.filter.keep(event):
                logger.info("Filtered event", extra={"event": event.short_summary})
                continue

            inserted = self.store.insert_event(event)
            if inserted:
                self.notifier.send_instant_alert(event)
            else:
                logger.info("Duplicate skipped", extra={"dedup_key": event.dedup_key})

        self._maybe_send_digests()

    def _maybe_send_digests(self) -> None:
        now = datetime.now(tz=timezone.utc)
        decision = self.scheduler.evaluate(now)

        if decision.send_hourly_digest:
            events = self.store.recent_events(hours=1)
            digest = self.digest_builder.build(events, "Hourly digest")
            self.notifier.send_message(digest)

        if decision.send_morning_digest:
            events = self.store.recent_events(hours=24)
            digest = self.digest_builder.build(events, "Morning digest 06:30 MSK")
            self.notifier.send_message(digest)
