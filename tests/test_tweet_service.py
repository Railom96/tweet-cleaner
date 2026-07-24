import sys
import types


class _TweepyException(Exception):
    pass


fake_tweepy = types.SimpleNamespace(
    Client=object,
    TweepyException=_TweepyException,
    TooManyRequests=_TweepyException,
    Unauthorized=_TweepyException,
    Forbidden=_TweepyException,
    NotFound=_TweepyException,
)
sys.modules.setdefault("tweepy", fake_tweepy)

import unittest
from datetime import date, datetime, timezone
from unittest.mock import Mock

from tweet_service import TweetService


class FakeParser:
    def load(self):
        return [
            {
                "id": "1",
                "text": "Old",
                "created_at": datetime(2020, 1, 1, tzinfo=timezone.utc),
                "favorite_count": 0,
                "retweet_count": 0,
                "is_reply": False,
                "is_retweet": False,
            },
            {
                "id": "2",
                "text": "New",
                "created_at": datetime(2024, 1, 1, tzinfo=timezone.utc),
                "favorite_count": 0,
                "retweet_count": 0,
                "is_reply": False,
                "is_retweet": False,
            },
        ]


class TweetServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = Mock()
        self.service = TweetService(client=self.client, parser=FakeParser())

    def test_find_tweets_before(self) -> None:
        tweets = self.service.find_tweets_before(date(2021, 1, 1))
        self.assertEqual([tweet["id"] for tweet in tweets], ["1"])

    def test_dry_run_does_not_call_api(self) -> None:
        result = self.service.delete_tweets(self.service.get_tweets(), dry_run=True)
        self.client.delete_tweet.assert_not_called()
        self.assertEqual(result["skipped"], 2)

    def test_real_deletion_calls_api(self) -> None:
        result = self.service.delete_tweets(self.service.get_tweets(), dry_run=False)
        self.assertEqual(self.client.delete_tweet.call_count, 2)
        self.assertEqual(result["deleted"], 2)


if __name__ == "__main__":
    unittest.main()
