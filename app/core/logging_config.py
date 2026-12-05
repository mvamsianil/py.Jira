import logging
from pathlib import Path

from app.core.config import settings


def configure_logging():
    log_directory = Path("logs")
    log_directory.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                log_directory / "pyjira.log",
                encoding="utf-8"
            )
        ],
        force=True
    )
