from __future__ import annotations

import logging
from typing import Iterable

import requests

from app.parsing.models import NormalizedEvent

logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id

    @property
    def enabled(self) -> bool:
        return bool(self.bot_token and self.chat_id)

    def send_message(self, text: str) -> bool:
        if not self.enabled:
            logger.info("Telegram disabled, skipping message")
            return False
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        resp = requests.post(url, json={"chat_id": self.chat_id, "text": text}, timeout=10)
        resp.raise_for_status()
        return True

    def send_instant_alert(self, event: NormalizedEvent) -> bool:
        body = (
            f"[{event.priority}] {event.issuer_name} | {event.event_type}\n"
            f"{event.short_summary}\n"
            f"Reason: {event.priority_reason}\n"
            f"Next: {event.suggested_next_step}\n"
            f"Source: {event.source_url}"
        )
        return self.send_message(body)

    def send_digest(self, title: str, events: Iterable[NormalizedEvent]) -> bool:
        lines = [f"{title}", ""]
        for event in events:
            lines.append(f"- [{event.priority}] {event.issuer_name}: {event.short_summary}")
        if len(lines) == 2:
            lines.append("No events in this period.")
        return self.send_message("\n".join(lines))
