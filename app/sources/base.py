from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from app.parsing.models import RawEvent


class SourceAdapter(ABC):
    name: str = "base"
    tier: int = 2

    @abstractmethod
    def fetch_events(self) -> List[RawEvent]:
        raise NotImplementedError
