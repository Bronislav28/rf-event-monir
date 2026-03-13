from __future__ import annotations

from typing import Iterable, List

from app.parsing.models import RawEvent
from app.sources.base import SourceAdapter


class EventCollector:
    def __init__(self, sources: Iterable[SourceAdapter]):
        self.sources = list(sources)

    def collect(self) -> List[tuple[int, RawEvent]]:
        collected: List[tuple[int, RawEvent]] = []
        for source in self.sources:
            for event in source.fetch_events():
                collected.append((source.tier, event))
        return collected
