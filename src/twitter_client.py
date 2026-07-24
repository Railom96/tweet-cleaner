import tweepy

from config import (
    API_KEY,
    API_SECRET,
    ACCESS_TOKEN,
    ACCESS_TOKEN_SECRET,
    BEARER_TOKEN
)


class TwitterClient:

    def __init__(self):

        self.client = tweepy.Client(
            bearer_token=BEARER_TOKEN,
            consumer_key=API_KEY,
            consumer_secret=API_SECRET,
            access_token=ACCESS_TOKEN,
            access_token_secret=ACCESS_TOKEN_SECRET,
            wait_on_rate_limit=True
        )

    def get_me(self):
        return self.client.get_me(user_fields=["username", "name"])

    def get_user_tweets(self, user_id, max_results=100):

        return self.client.get_users_tweets(
            id=user_id,
            max_results=max_results,
            tweet_fields=["created_at"]
        )

    def delete_tweet(self, tweet_id):
        return self.client.delete_tweet(tweet_id)