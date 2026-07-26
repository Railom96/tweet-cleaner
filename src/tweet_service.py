from datetime import date, datetime
from typing import Any, Callable

from config import ARCHIVE_PATH
from parsers.archive_parser import ArchiveParser
from twitter_client import TwitterClient, TwitterClientError
from utils.dates import cutoff_from_days
from utils.logger import get_logger


class TweetService:
    def __init__(
        self,
        client: TwitterClient | None = None,
        parser: ArchiveParser | None = None,
    ) -> None:
        self.client = client or TwitterClient()
        self.parser = parser or ArchiveParser(ARCHIVE_PATH)
        self._tweets: list[dict[str, Any]] | None = None
        self.logger = get_logger()

    def get_current_user(self) -> Any:
        response = self.client.get_me()

        if response.data is None:
            raise TwitterClientError("The X API did not return the authenticated user.")

        return response.data

    def get_tweets(self) -> list[dict[str, Any]]:
        if self._tweets is None:
            self._tweets = self.parser.load()

        return self._tweets

    def get_statistics(self) -> dict[str, int | datetime | None]:
        tweets = self.get_tweets()

        valid_dates = [
            tweet["created_at"] for tweet in tweets if tweet["created_at"] is not None
        ]

        return {
            "total": len(tweets),
            "originals": sum(
                1
                for tweet in tweets
                if not tweet["is_reply"] and not tweet["is_retweet"]
            ),
            "replies": sum(1 for tweet in tweets if tweet["is_reply"]),
            "retweets": sum(1 for tweet in tweets if tweet["is_retweet"]),
            "oldest": min(valid_dates) if valid_dates else None,
            "newest": max(valid_dates) if valid_dates else None,
        }

    def list_tweets(self) -> list[dict[str, Any]]:
        tweets = self.get_tweets()

        dated = [tweet for tweet in tweets if tweet["created_at"] is not None]

        undated = [tweet for tweet in tweets if tweet["created_at"] is None]

        dated.sort(
            key=lambda tweet: tweet["created_at"],
            reverse=True,
        )

        return dated + undated

    def find_tweets_before(
        self,
        cutoff_date: date,
    ) -> list[dict[str, Any]]:
        filtered = [
            tweet
            for tweet in self.get_tweets()
            if tweet["created_at"] is not None
            and tweet["created_at"].date() < cutoff_date
        ]

        return sorted(
            filtered,
            key=lambda tweet: tweet["created_at"],
            reverse=True,
        )

    def find_tweets_older_than(
        self,
        days: int,
        today: date | None = None,
    ) -> list[dict[str, Any]]:
        return self.find_tweets_before(cutoff_from_days(days, today))

    def delete_tweets(
        self,
        tweets: list[dict[str, Any]],
        dry_run: bool = True,
        on_progress: Callable[[int], None] | None = None,
    ) -> dict[str, int | bool]:
        result: dict[str, int | bool] = {
            "selected": len(tweets),
            "deleted": 0,
            "skipped": 0,
            "errors": 0,
            "aborted": False,
        }

        consecutive_errors = 0
        max_consecutive_errors = 5

        for tweet in tweets:
            tweet_id = str(tweet.get("id", "")).strip()

            if not tweet_id:
                result["skipped"] += 1

                self.logger.warning("SKIPPED | missing tweet id")

                if on_progress:
                    on_progress(1)

                continue

            if dry_run:
                result["skipped"] += 1

                self.logger.info(
                    "DRY_RUN | tweet_id=%s",
                    tweet_id,
                )

                if on_progress:
                    on_progress(1)

                continue

            try:
                self.client.delete_tweet(tweet_id)

                result["deleted"] += 1
                consecutive_errors = 0

                self.logger.info(
                    "DELETED | tweet_id=%s",
                    tweet_id,
                )

            except TwitterClientError as error:
                result["errors"] += 1
                consecutive_errors += 1

                self.logger.error(
                    "ERROR | tweet_id=%s | " "consecutive_errors=%s | %s",
                    tweet_id,
                    consecutive_errors,
                    error,
                )

                if consecutive_errors >= max_consecutive_errors:
                    result["aborted"] = True

                    self.logger.critical(
                        "ABORTED | " "reason=too_many_consecutive_errors | " "count=%s",
                        consecutive_errors,
                    )

            if on_progress:
                on_progress(1)

            if result["aborted"]:
                break

        return result
