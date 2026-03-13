from __future__ import annotations

from app.parsing.models import NormalizedEvent

A_EVENTS = {
    "key rate decisions of Bank of Russia",
    "sanctions",
    "Russia-US-Ukraine negotiations",
    "geopolitical events affecting Russian market",
    "earnings / financial results",
    "buyback",
}
B_EVENTS = {
    "dividends",
    "index inclusion / exclusion",
    "investor day",
    "oil market balance / major oil news",
    "Russian inflation",
}


class PriorityScorer:
    def score(self, event: NormalizedEvent) -> NormalizedEvent:
        reasons = []

        if event.source_tier == 1:
            reasons.append("Tier-1 official source")
        elif event.source_tier == 2:
            reasons.append("Tier-2 financial media source")
        else:
            reasons.append("Tier-3 experimental source")

        if event.event_type in A_EVENTS:
            priority = "A"
            reasons.append(f"High-impact event type: {event.event_type}")
            next_step = "Review exposure and update intraday scenario"
        elif event.event_type in B_EVENTS:
            priority = "B"
            reasons.append(f"Medium-impact event type: {event.event_type}")
            next_step = "Monitor tape and prepare conditional action"
        else:
            priority = "C"
            reasons.append(f"Lower-impact event type: {event.event_type}")
            next_step = "Log and monitor for follow-up confirmations"

        if event.source_tier == 3 and priority == "A":
            priority = "B"
            reasons.append("Downgraded because Tier-3 is not eligible for default A")

        event.priority = priority
        event.priority_reason = "; ".join(reasons)
        event.suggested_next_step = next_step
        return event
