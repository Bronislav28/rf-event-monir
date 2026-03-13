from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Optional


SUPPORTED_LANGUAGES = {"ru", "en", "fr"}


@dataclass
class RawEvent:
    title: str
    body: str
    source_name: str
    source_url: str
    published_at: datetime
    language: str = "ru"
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class NormalizedEvent:
    ticker: str
    issuer_name: str
    event_type: str
    short_summary: str
    source_url: str
    publication_time: datetime
    session_phase: str
    priority: str
    priority_reason: str
    suggested_next_step: str
    source_tier: int
    source_name: str
    language: str = "ru"
    dedup_key: Optional[str] = None

    @classmethod
    def empty(cls) -> "NormalizedEvent":
        now = datetime.now(tz=timezone.utc)
        return cls(
            ticker="N/A",
            issuer_name="N/A",
            event_type="corporate disclosures",
            short_summary="",
            source_url="",
            publication_time=now,
            session_phase="pre-market",
            priority="C",
            priority_reason="Default fallback",
            suggested_next_step="Monitor updates",
            source_tier=2,
            source_name="unknown",
            language="ru",
        )
