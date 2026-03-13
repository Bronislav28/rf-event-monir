from __future__ import annotations

import hashlib

from app.parsing.models import NormalizedEvent


class Deduplicator:
    @staticmethod
    def build_key(event: NormalizedEvent) -> str:
        payload = "|".join(
            [
                event.issuer_name.lower(),
                event.event_type.lower(),
                event.short_summary.lower(),
                event.source_url.lower(),
                event.publication_time.strftime("%Y-%m-%dT%H"),
            ]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def assign(self, event: NormalizedEvent) -> NormalizedEvent:
        event.dedup_key = self.build_key(event)
        return event
