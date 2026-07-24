import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(ENV_PATH)

ARCHIVE_PATH = Path(os.getenv("TWEETS_ARCHIVE_PATH", PROJECT_ROOT / "data" / "tweets.js"))
LOG_PATH = Path(os.getenv("LOG_PATH", PROJECT_ROOT / "logs" / "delete.log"))


@dataclass(frozen=True)
class TwitterSettings:
    api_key: str
    api_secret: str
    access_token: str
    access_token_secret: str
    bearer_token: str | None = None


class ConfigurationError(RuntimeError):
    """Raised when required environment variables are missing."""


def get_twitter_settings() -> TwitterSettings:
    values = {
        "API_KEY": os.getenv("API_KEY", "").strip(),
        "API_SECRET": os.getenv("API_SECRET", "").strip(),
        "ACCESS_TOKEN": os.getenv("ACCESS_TOKEN", "").strip(),
        "ACCESS_TOKEN_SECRET": os.getenv("ACCESS_TOKEN_SECRET", "").strip(),
    }

    missing = [name for name, value in values.items() if not value]
    if missing:
        raise ConfigurationError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    return TwitterSettings(
        api_key=values["API_KEY"],
        api_secret=values["API_SECRET"],
        access_token=values["ACCESS_TOKEN"],
        access_token_secret=values["ACCESS_TOKEN_SECRET"],
        bearer_token=os.getenv("BEARER_TOKEN", "").strip() or None,
    )
