from datetime import datetime, timezone

from app.parsing.models import NormalizedEvent
from app.storage.sqlite_store import SQLiteEventStore


def test_sqlite_store_deduplicates(tmp_path) -> None:
    store = SQLiteEventStore(str(tmp_path / "events.db"))
    event = NormalizedEvent(
        ticker="GAZP",
        issuer_name="Gazprom",
        event_type="earnings / financial results",
        short_summary="Gazprom posts quarterly report",
        source_url="https://example.com/gazp",
        publication_time=datetime.now(tz=timezone.utc),
        session_phase="regular",
        priority="A",
        priority_reason="Tier-1 official source",
        suggested_next_step="Review positions",
        source_tier=1,
        source_name="official_disclosures",
        language="en",
        dedup_key="same",
    )

    assert store.insert_event(event) is True
    assert store.insert_event(event) is False
