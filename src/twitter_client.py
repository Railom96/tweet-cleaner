import time
from typing import Any

import requests
import tweepy

from config import TwitterSettings, get_twitter_settings
from utils.logger import get_logger


class TwitterClientError(RuntimeError):
    """Readable wrapper for errors returned by the X API."""


class TwitterConnectionError(TwitterClientError):
    """Raised when communication with the X API repeatedly fails."""


class TwitterClient:
    def __init__(
        self,
        settings: TwitterSettings | None = None,
    ) -> None:
        settings = settings or get_twitter_settings()

        self.logger = get_logger()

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
            return self.client.get_me(
                user_fields=["username", "name"],
            )

        except requests.exceptions.RequestException as error:
            raise TwitterConnectionError(
                f"Could not connect to the X API: {error}"
            ) from error

        except tweepy.TweepyException as error:
            raise TwitterClientError(
                f"Could not authenticate with the X API: {error}"
            ) from error

    def delete_tweet(
        self,
        tweet_id: str,
        max_retries: int = 4,
    ) -> Any:
        """
        Delete a tweet and retry transient connection or server errors.

        With four attempts, retries wait 2, 4 and 8 seconds.
        """

        for attempt in range(1, max_retries + 1):
            try:
                return self.client.delete_tweet(
                    tweet_id,
                    user_auth=True,
                )

            except tweepy.TooManyRequests as error:
                raise TwitterClientError(
                    "X API rate limit reached. "
                    "Try the operation again after the limit resets."
                ) from error

            except tweepy.Unauthorized as error:
                raise TwitterClientError(
                    "X API rejected the credentials. "
                    "Check the access tokens and application permissions."
                ) from error

            except tweepy.Forbidden as error:
                raise TwitterClientError(
                    "The X API did not allow this tweet to be deleted. "
                    "Confirm that the tweet belongs to the authenticated "
                    "account and that the application has Read and Write "
                    "permission."
                ) from error

            except tweepy.NotFound as error:
                raise TwitterClientError(
                    "Tweet not found or it was already deleted."
                ) from error

            except requests.exceptions.RequestException as error:
                if attempt >= max_retries:
                    raise TwitterConnectionError(
                        "Connection with the X API failed after "
                        f"{max_retries} attempts: {error}"
                    ) from error

                wait_seconds = 2**attempt

                self.logger.warning(
                    "RETRY | tweet_id=%s | attempt=%s/%s | " "waiting=%ss | error=%s",
                    tweet_id,
                    attempt,
                    max_retries,
                    wait_seconds,
                    error,
                )

                time.sleep(wait_seconds)

            except tweepy.TwitterServerError as error:
                if attempt >= max_retries:
                    raise TwitterClientError(
                        "The X API returned a server error after "
                        f"{max_retries} attempts: {error}"
                    ) from error

                wait_seconds = 2**attempt

                self.logger.warning(
                    "SERVER_RETRY | tweet_id=%s | attempt=%s/%s | "
                    "waiting=%ss | error=%s",
                    tweet_id,
                    attempt,
                    max_retries,
                    wait_seconds,
                    error,
                )

                time.sleep(wait_seconds)

            except tweepy.TweepyException as error:
                raise TwitterClientError(f"X API error: {error}") from error

        raise TwitterClientError("The tweet deletion operation ended unexpectedly.")
