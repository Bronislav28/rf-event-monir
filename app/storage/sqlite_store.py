from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List

from app.parsing.models import NormalizedEvent


class SQLiteEventStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        with closing(self._connect()) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dedup_key TEXT UNIQUE NOT NULL,
                    ticker TEXT NOT NULL,
                    issuer_name TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    short_summary TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    publication_time TEXT NOT NULL,
                    session_phase TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    priority_reason TEXT NOT NULL,
                    suggested_next_step TEXT NOT NULL,
                    source_tier INTEGER NOT NULL,
                    source_name TEXT NOT NULL,
                    language TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def insert_event(self, event: NormalizedEvent) -> bool:
        with closing(self._connect()) as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO events (
                        dedup_key, ticker, issuer_name, event_type, short_summary,
                        source_url, publication_time, session_phase, priority,
                        priority_reason, suggested_next_step, source_tier,
                        source_name, language, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        event.dedup_key,
                        event.ticker,
                        event.issuer_name,
                        event.event_type,
                        event.short_summary,
                        event.source_url,
                        event.publication_time.isoformat(),
                        event.session_phase,
                        event.priority,
                        event.priority_reason,
                        event.suggested_next_step,
                        event.source_tier,
                        event.source_name,
                        event.language,
                        datetime.now(tz=timezone.utc).isoformat(),
                    ),
                )
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def recent_events(self, hours: int = 1) -> List[NormalizedEvent]:
        threshold = datetime.now(tz=timezone.utc) - timedelta(hours=hours)
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT ticker, issuer_name, event_type, short_summary, source_url,
                       publication_time, session_phase, priority, priority_reason,
                       suggested_next_step, source_tier, source_name, language, dedup_key
                FROM events
                WHERE publication_time >= ?
                ORDER BY publication_time DESC
                """,
                (threshold.isoformat(),),
            ).fetchall()

        return [
            NormalizedEvent(
                ticker=row[0],
                issuer_name=row[1],
                event_type=row[2],
                short_summary=row[3],
                source_url=row[4],
                publication_time=datetime.fromisoformat(row[5]),
                session_phase=row[6],
                priority=row[7],
                priority_reason=row[8],
                suggested_next_step=row[9],
                source_tier=row[10],
                source_name=row[11],
                language=row[12],
                dedup_key=row[13],
            )
            for row in rows
        ]
