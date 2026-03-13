from __future__ import annotations

from datetime import datetime, timezone
from typing import List

from app.parsing.models import RawEvent
from app.sources.base import SourceAdapter


class OfficialDisclosureSource(SourceAdapter):
    name = "official_disclosures"
    tier = 1

    def fetch_events(self) -> List[RawEvent]:
        return [
            RawEvent(
                title="Sberbank to release quarterly financial results",
                body="Official disclosure: financial results publication date confirmed.",
                source_name=self.name,
                source_url="https://example.com/disclosure/sber-q-results",
                published_at=datetime.now(tz=timezone.utc),
                language="en",
            )
        ]


class FinancialMediaSource(SourceAdapter):
    name = "financial_media"
    tier = 2

    def fetch_events(self) -> List[RawEvent]:
        return [
            RawEvent(
                title="Банк России может сохранить ставку",
                body="СМИ сообщают о вероятности сохранения ключевой ставки на ближайшем заседании.",
                source_name=self.name,
                source_url="https://example.com/media/cbr-key-rate",
                published_at=datetime.now(tz=timezone.utc),
                language="ru",
            )
        ]


class ExperimentalNoiseSource(SourceAdapter):
    name = "experimental_social"
    tier = 3

    def fetch_events(self) -> List[RawEvent]:
        return [
            RawEvent(
                title="Forum rumor about oil sanctions",
                body="Unverified forum post mentions possible new restrictions.",
                source_name=self.name,
                source_url="https://example.com/forum/rumor",
                published_at=datetime.now(tz=timezone.utc),
                language="en",
            )
        ]
