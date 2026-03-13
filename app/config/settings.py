from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from dotenv import load_dotenv


DEFAULT_WATCHLIST = [
    "Rosneft",
    "NOVATEK",
    "Sberbank",
    "Gazprom",
    "LUKOIL",
    "T-Technologies",
    "RUSAL",
    "Yandex",
    "PhosAgro",
    "VTB",
    "Polyus",
    "Positive Technologies",
    "Ozon",
    "MTS",
    "Samolet",
    "VK",
    "AFK Sistema",
    "Gazprom Neft",
    "Moscow Exchange",
    "ALROSA",
]


@dataclass
class AppSettings:
    app_env: str = "dev"
    timezone: str = "Europe/Moscow"
    db_path: str = "data/events.db"
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    morning_digest_time: str = "06:30"
    hourly_digest_start_hour: int = 7
    log_level: str = "INFO"
    watchlist: List[str] = field(default_factory=lambda: DEFAULT_WATCHLIST.copy())

    @classmethod
    def load(cls, env_file: str = ".env") -> "AppSettings":
        load_dotenv(env_file)
        watchlist_raw = os.getenv("WATCHLIST", "")
        watchlist = (
            [item.strip() for item in watchlist_raw.split(",") if item.strip()]
            if watchlist_raw
            else DEFAULT_WATCHLIST.copy()
        )
        return cls(
            app_env=os.getenv("APP_ENV", "dev"),
            timezone=os.getenv("TIMEZONE", "Europe/Moscow"),
            db_path=os.getenv("DB_PATH", "data/events.db"),
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", ""),
            morning_digest_time=os.getenv("MORNING_DIGEST_TIME", "06:30"),
            hourly_digest_start_hour=int(os.getenv("HOURLY_DIGEST_START_HOUR", "7")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            watchlist=watchlist,
        )

    def ensure_data_dirs(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
