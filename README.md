# RF Event Monitor (MVP)

Local-first event monitoring service for a retail trader focused on Russian equities and macro/news-driven catalysts.

## What it does

- Monitors placeholder source adapters grouped by quality tiers (Tier 1/2/3).
- Normalizes multilingual incoming events (`ru`, `en`, `fr`) to one schema.
- Filters for relevance to a fixed Russian watchlist + key macro themes.
- Assigns event priority (`A/B/C`) with explicit reasoning.
- Deduplicates events before insert/alert.
- Stores all accepted signals in SQLite.
- Sends Telegram notifications for:
  - instant alerts
  - hourly digest (every hour from 07:00 MSK)
  - morning digest (06:30 MSK)
- Uses structured JSON logging.
- Includes unit tests.
- Optional Docker support (local Python workflow is preferred).

## Project tree

```text
app/
  config/
    settings.py
  deduplication/
    service.py
  filtering/
    rules.py
  ingestion/
    collector.py
    pipeline.py
  journal/
    logger.py
  normalization/
    normalizer.py
  notifications/
    digests.py
    telegram.py
  parsing/
    models.py
  scheduler/
    service.py
  scoring/
    priority.py
  sources/
    base.py
    placeholders.py
  storage/
    sqlite_store.py
  main.py

tests/
  test_dedup.py
  test_scheduler.py
  test_scoring.py
  test_storage.py

.env.example
Dockerfile
README.md
requirements.txt
pytest.ini
```

## Implemented vs placeholders

### Implemented

- **Configuration**: `.env` loading, default watchlist, scheduling/logging/db settings.
- **Data models**: raw and normalized event schemas with required alert fields.
- **Normalization**: issuer detection, event-type keyword mapping, language handling, session phase.
- **Filtering**: allowed event-type checks + watchlist/macro relevance + Tier-3 guardrails.
- **Scoring**: `A/B/C` with explicit reasons and suggested next step.
- **Deduplication**: deterministic event hash key.
- **Storage**: SQLite schema, insert with unique dedup constraint, recent events query.
- **Notifications**: Telegram notifier and digest formatting.
- **Scheduler**: morning digest at 06:30 MSK + hourly digest from 07:00 MSK.
- **Pipeline orchestration**: collect → normalize → score → dedup → filter → persist → notify.
- **Tests**: basic unit coverage for scorer, dedup, scheduler, and storage dedup.

### Placeholders / mock implementations

- **Source adapters in `app/sources/placeholders.py`** are demo stubs returning static sample events.
- No real integrations yet for:
  - MOEX/issuer disclosure feeds
  - Bank of Russia calendar/decisions feed
  - curated financial media connectors
  - experimental social/forum connectors

## Event schema

Every alert carries:
- ticker
- issuer name
- event type
- short summary
- source URL
- publication time
- session phase
- priority A/B/C
- priority reason
- suggested next step

## Source tiers

- **Tier 1:** official disclosures/exchange notices/official calendars/Bank of Russia
- **Tier 2:** financial media
- **Tier 3:** experimental noisy sources (social/forums); **not trusted for default A-priority output**

## Watchlist

Rosneft, NOVATEK, Sberbank, Gazprom, LUKOIL, T-Technologies, RUSAL, Yandex, PhosAgro, VTB, Polyus, Positive Technologies, Ozon, MTS, Samolet, VK, AFK Sistema, Gazprom Neft, Moscow Exchange, ALROSA.

## Exact local run instructions (macOS)

### 1) Python version

Use **Python 3.12** (3.11+ also works, but 3.12 is the target):

```bash
python3 --version
```

If needed (Homebrew):

```bash
brew install python@3.12
```

### 2) Virtual environment setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python --version
```

### 3) Dependency install

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4) Environment variables required

Create env file from template:

```bash
cp .env.example .env
```

Minimum required variables:

- `APP_ENV`
- `TIMEZONE`
- `DB_PATH`
- `MORNING_DIGEST_TIME`
- `HOURLY_DIGEST_START_HOUR`
- `LOG_LEVEL`
- `WATCHLIST`

For actual Telegram delivery (required for alerts to be sent):

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Example snippet:

```env
APP_ENV=dev
TIMEZONE=Europe/Moscow
DB_PATH=data/events.db
MORNING_DIGEST_TIME=06:30
HOURLY_DIGEST_START_HOUR=7
LOG_LEVEL=INFO
TELEGRAM_BOT_TOKEN=<your-bot-token>
TELEGRAM_CHAT_ID=<your-chat-id>
WATCHLIST=Rosneft,NOVATEK,Sberbank,Gazprom,LUKOIL,T-Technologies,RUSAL,Yandex,PhosAgro,VTB,Polyus,Positive Technologies,Ozon,MTS,Samolet,VK,AFK Sistema,Gazprom Neft,Moscow Exchange,ALROSA
```

### 5) Test command

```bash
pytest -q
```

### 6) Run one polling cycle

Runs one end-to-end cycle: collect, normalize, score, dedup, filter, store, instant-alert, digest check.

```bash
python -m app.main
```

### 7) Run scheduler (continuous mode)

Runs continuously every 60 seconds and triggers:

- hourly digest each hour starting from 07:00 MSK
- morning digest at 06:30 MSK

```bash
python -m app.main --loop
```

## Tests

```bash
pytest -q
```

## What is still missing before real Telegram MVP alerts work

1. **Real data ingestion adapters**
   - Replace placeholder sources with production connectors for Tier 1/2/3.
2. **Source polling/crawl reliability hardening**
   - Retries, backoff, timeout strategy per connector, and source health metrics.
3. **Ticker mapping layer**
   - Robust issuer aliases + mapping to true MOEX tickers (current ticker field is simplified).
4. **Parsing quality improvements**
   - Better NLP/rules for multilingual extraction to reduce false positives.
5. **Operational deployment defaults**
   - Persistent process manager (launchd/supervisor), log rotation, and monitoring hooks.
6. **Telegram production checks**
   - Ensure bot is added to target chat/channel and `TELEGRAM_CHAT_ID` is correct.
7. **Idempotent scheduling state**
   - Optional run ledger to avoid duplicate digest sends in clustered/restarted scenarios.

## Notes and extension points

- Broker integration and autotrading are intentionally not implemented.
- The code is designed to be extensible for future:
  - paper trading layer
  - broker adapter
  - risk engine
- Current source adapters are placeholders with stable interfaces; replace them with real connectors incrementally.

## Optional Docker

```bash
docker build -t rf-event-monitor .
docker run --rm --env-file .env rf-event-monitor
```

Docker is optional; local-first usage is the primary target.
