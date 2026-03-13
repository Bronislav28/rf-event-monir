from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from app.parsing.models import NormalizedEvent


class DigestBuilder:
    def build(self, events: Iterable[NormalizedEvent], header: str) -> str:
        grouped = defaultdict(list)
        for event in events:
            grouped[event.priority].append(event)

        lines = [header]
        for priority in ["A", "B", "C"]:
            lines.append(f"\nPriority {priority}:")
            if not grouped[priority]:
                lines.append("- None")
                continue
            for ev in grouped[priority]:
                lines.append(f"- {ev.issuer_name} | {ev.event_type} | {ev.short_summary}")
        return "\n".join(lines)
