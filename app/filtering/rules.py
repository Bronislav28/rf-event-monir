from __future__ import annotations

from app.parsing.models import NormalizedEvent


ALLOWED_EVENT_TYPES = {
    "dividends",
    "earnings / financial results",
    "buyback",
    "index inclusion / exclusion",
    "investor day",
    "corporate disclosures",
    "earnings calendar",
    "key rate decisions of Bank of Russia",
    "oil market balance / major oil news",
    "sanctions",
    "Russia-US-Ukraine negotiations",
    "geopolitical events affecting Russian market",
    "Russian inflation",
}


class EventFilter:
    def __init__(self, watchlist: list[str]):
        self.watchlist = set(watchlist)

    def keep(self, event: NormalizedEvent) -> bool:
        if event.event_type not in ALLOWED_EVENT_TYPES:
            return False

        is_macro = event.issuer_name == "Macro/Russia"
        is_watchlist = event.issuer_name in self.watchlist
        if not (is_watchlist or is_macro):
            return False

        if event.source_tier == 3 and event.priority == "A":
            return False

        return True
