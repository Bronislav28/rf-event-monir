from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from app.parsing.models import NormalizedEvent, RawEvent, SUPPORTED_LANGUAGES

EVENT_KEYWORDS = {
    "dividends": ["dividend", "дивиденд", "dividende"],
    "earnings / financial results": ["earnings", "financial results", "результат", "résultats"],
    "buyback": ["buyback", "обратный выкуп", "rachat"],
    "index inclusion / exclusion": ["index", "индекс", "indice"],
    "investor day": ["investor day", "день инвестора", "journée investisseurs"],
    "corporate disclosures": ["disclosure", "раскрытие", "publication"],
    "earnings calendar": ["calendar", "календарь", "calendrier"],
    "key rate decisions of Bank of Russia": ["key rate", "ключевой ставк", "taux directeur"],
    "oil market balance / major oil news": ["oil", "нефть", "pétrole"],
    "sanctions": ["sanction", "санкц", "sanction"],
    "Russia-US-Ukraine negotiations": ["negotiation", "переговор", "négociation"],
    "geopolitical events affecting Russian market": ["geopolitical", "геополит", "géopolit"],
    "Russian inflation": ["inflation", "инфляц", "inflation"],
}


class EventNormalizer:
    def __init__(self, watchlist: list[str], timezone: str = "Europe/Moscow"):
        self.watchlist = watchlist
        self.timezone = ZoneInfo(timezone)

    def normalize(self, raw: RawEvent, source_tier: int) -> NormalizedEvent:
        lowered = f"{raw.title} {raw.body}".lower()
        issuer = self._extract_issuer(lowered)
        event_type = self._extract_event_type(lowered)
        language = raw.language.lower()
        if language not in SUPPORTED_LANGUAGES:
            language = "en"

        local_time = raw.published_at.astimezone(self.timezone)
        phase = self._session_phase(local_time)

        return NormalizedEvent(
            ticker=issuer.upper()[:12],
            issuer_name=issuer,
            event_type=event_type,
            short_summary=raw.title.strip()[:220],
            source_url=raw.source_url,
            publication_time=raw.published_at,
            session_phase=phase,
            priority="C",
            priority_reason="Pending scoring",
            suggested_next_step="Review event context",
            source_tier=source_tier,
            source_name=raw.source_name,
            language=language,
        )

    def _extract_issuer(self, text: str) -> str:
        for issuer in self.watchlist:
            if issuer.lower() in text:
                return issuer
        return "Macro/Russia"

    def _extract_event_type(self, text: str) -> str:
        for event_type, keywords in EVENT_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                return event_type
        return "corporate disclosures"

    @staticmethod
    def _session_phase(local_time: datetime) -> str:
        hour = local_time.hour
        if hour < 10:
            return "pre-market"
        if hour < 19:
            return "regular"
        return "post-market"
