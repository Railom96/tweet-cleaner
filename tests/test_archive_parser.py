import tempfile
import unittest
from pathlib import Path

from parsers.archive_parser import ArchiveParser, ArchiveParserError


VALID_ARCHIVE = '''window.YTD.tweets.part0 = [
  {"tweet": {
    "id_str": "123",
    "full_text": "Hello world",
    "created_at": "Wed Jan 01 12:00:00 +0000 2020",
    "favorite_count": "5",
    "retweet_count": "2",
    "in_reply_to_status_id": null
  }}
]'''


class ArchiveParserTests(unittest.TestCase):
    def test_load_normalizes_tweet(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tweets.js"
            path.write_text(VALID_ARCHIVE, encoding="utf-8")

            tweets = ArchiveParser(path).load()

            self.assertEqual(len(tweets), 1)
            self.assertEqual(tweets[0]["id"], "123")
            self.assertEqual(tweets[0]["favorite_count"], 5)
            self.assertFalse(tweets[0]["is_reply"])

    def test_missing_file_raises_error(self) -> None:
        with self.assertRaises(ArchiveParserError):
            ArchiveParser("missing.js").load()


if __name__ == "__main__":
    unittest.main()
