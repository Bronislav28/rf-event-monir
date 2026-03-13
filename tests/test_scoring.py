from datetime import datetime, timezone

from app.parsing.models import NormalizedEvent
from app.scoring.priority import PriorityScorer


def test_priority_scoring_tier3_downgrades_a() -> None:
    event = NormalizedEvent(
        ticker="SBER",
        issuer_name="Sberbank",
        event_type="sanctions",
        short_summary="Possible sanctions update",
        source_url="https://example.com",
        publication_time=datetime.now(tz=timezone.utc),
        session_phase="regular",
        priority="C",
        priority_reason="",
        suggested_next_step="",
        source_tier=3,
        source_name="experimental_social",
        language="en",
    )
    scored = PriorityScorer().score(event)
    assert scored.priority == "B"
    assert "Downgraded" in scored.priority_reason
