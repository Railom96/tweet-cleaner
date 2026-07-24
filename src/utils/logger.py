import logging
from pathlib import Path

from config import LOG_PATH


def get_logger(log_path: Path = LOG_PATH) -> logging.Logger:
    """Create and reuse the application file logger."""
    logger = logging.getLogger("tweet_cleaner")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(handler)
    logger.propagate = False
    return logger
