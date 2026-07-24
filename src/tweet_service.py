from datetime import datetime
from typing import Any

from parsers.archive_parser import ArchiveParser
from twitter_client import TwitterClient


class TweetService:

    def __init__(self) -> None:
        self.client = TwitterClient()
        self.parser = ArchiveParser()
        self._tweets: list[dict[str, Any]] | None = None

    def get_current_user(self):
        response = self.client.get_me()
        return response.data

    def get_tweets(self) -> list[dict[str, Any]]:
        if self._tweets is None:
            self._tweets = self.parser.load()

        return self._tweets

    def get_statistics(self) -> dict[str, int | datetime | None]:
        tweets = self.get_tweets()

        replies = sum(tweet["is_reply"] for tweet in tweets)
        retweets = sum(tweet["is_retweet"] for tweet in tweets)

        originals = sum(
            not tweet["is_reply"] and not tweet["is_retweet"]
            for tweet in tweets
        )

        valid_dates = [
            tweet["created_at"]
            for tweet in tweets
            if tweet["created_at"] is not None
        ]

        oldest = min(valid_dates) if valid_dates else None
        newest = max(valid_dates) if valid_dates else None

        return {
            "total": len(tweets),
            "originals": originals,
            "replies": replies,
            "retweets": retweets,
            "oldest": oldest,
            "newest": newest,
        }

    def list_tweets(self) -> list[dict[str, Any]]:
        """Retorna os tweets do mais recente para o mais antigo."""

        tweets = self.get_tweets()

        dated_tweets = [
            tweet
            for tweet in tweets
            if tweet["created_at"] is not None
        ]

        undated_tweets = [
            tweet
            for tweet in tweets
            if tweet["created_at"] is None
        ]

        dated_tweets.sort(
            key=lambda tweet: tweet["created_at"],
            reverse=True,
        )

        return dated_tweets + undated_tweets