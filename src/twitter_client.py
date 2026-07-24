from typing import Any

import tweepy

from config import TwitterSettings, get_twitter_settings


class TwitterClientError(RuntimeError):
    """Readable wrapper for errors returned by the X API."""


class TwitterClient:
    def __init__(self, settings: TwitterSettings | None = None) -> None:
        settings = settings or get_twitter_settings()

        self.client = tweepy.Client(
            bearer_token=settings.bearer_token,
            consumer_key=settings.api_key,
            consumer_secret=settings.api_secret,
            access_token=settings.access_token,
            access_token_secret=settings.access_token_secret,
            wait_on_rate_limit=True,
        )

    def get_me(self) -> Any:
        try:
            return self.client.get_me(user_fields=["username", "name"])
        except tweepy.TweepyException as error:
            raise TwitterClientError(
                f"Could not authenticate with the X API: {error}"
            ) from error

    def delete_tweet(self, tweet_id: str) -> Any:
        try:
            return self.client.delete_tweet(tweet_id)
        except tweepy.TooManyRequests as error:
            raise TwitterClientError(
                "X API rate limit reached. Try again later."
            ) from error
        except tweepy.Unauthorized as error:
            raise TwitterClientError(
                "X API rejected the credentials or write permission is missing."
            ) from error
        except tweepy.Forbidden as error:
            raise TwitterClientError(
                "The X API did not allow this tweet to be deleted."
            ) from error
        except tweepy.NotFound as error:
            raise TwitterClientError(
                "Tweet not found or it was already deleted."
            ) from error
        except tweepy.TweepyException as error:
            raise TwitterClientError(f"X API error: {error}") from error
