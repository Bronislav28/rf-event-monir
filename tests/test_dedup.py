from datetime import datetime, timezone

from app.deduplication.service import Deduplicator
from app.parsing.models import NormalizedEvent


def _event() -> NormalizedEvent:
    return NormalizedEvent(
        ticker="SBER",
        issuer_name="Sberbank",
        event_type="dividends",
        short_summary="Dividend recommendation",
        source_url="https://example.com/div",
        publication_time=datetime(2026, 1, 1, tzinfo=timezone.utc),
        session_phase="pre-market",
        priority="B",
        priority_reason="",
        suggested_next_step="",
        source_tier=1,
        source_name="official_disclosures",
        language="en",
    )


def test_dedup_is_stable() -> None:
    d = Deduplicator()
    assert d.build_key(_event()) == d.build_key(_event())
