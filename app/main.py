from __future__ import annotations

import argparse
import time

from app.config.settings import AppSettings
from app.ingestion.pipeline import MonitoringPipeline
from app.journal.logger import setup_logging


def main() -> None:
    parser = argparse.ArgumentParser(description="RF Event Monitoring Service")
    parser.add_argument("--loop", action="store_true", help="Run continuously every 60 seconds")
    args = parser.parse_args()

    settings = AppSettings.load()
    settings.ensure_data_dirs()
    setup_logging(settings.log_level)

    pipeline = MonitoringPipeline(settings)

    if args.loop:
        while True:
            pipeline.run_once()
            time.sleep(60)
    else:
        pipeline.run_once()


if __name__ == "__main__":
    main()
