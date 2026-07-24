# Tweet Cleaner

Tweet Cleaner is a Python CLI application that reads your exported X (Twitter) archive, lets you preview old tweets, and deletes selected tweets through the X API.

The archive is used for local filtering, so the application does not need to list your entire timeline through the API. **Dry Run is enabled by default**, and real deletion requires two explicit confirmations.

## Features

- Authentication with the X API
- Local parsing of `data/tweets.js`
- Tweet statistics and listing
- Filter by cutoff date
- Filter tweets older than a number of days
- Dry Run enabled by default
- Real deletion through `delete_tweet`
- Progress bar and operation summary
- Error handling for authentication, permissions, rate limits and missing tweets
- File logs in `logs/delete.log`
- Basic automated tests
- Docker support

## Requirements

- Python 3.12+
- An X developer application with user authentication and write permission
- Your X account archive containing `tweets.js`

## Project structure

```text
tweet-cleaner/
├── data/
│   └── tweets.js              # ignored by Git
├── logs/
│   └── delete.log             # generated at runtime
├── src/
│   ├── cli/menu.py
│   ├── parsers/archive_parser.py
│   ├── utils/dates.py
│   ├── utils/logger.py
│   ├── config.py
│   ├── main.py
│   ├── tweet_service.py
│   └── twitter_client.py
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── LICENSE
├── README.md
└── requirements.txt
```

## Installation

```bash
git clone https://github.com/your-username/tweet-cleaner.git
cd tweet-cleaner
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your X credentials to `.env`:

```env
API_KEY=
API_SECRET=
ACCESS_TOKEN=
ACCESS_TOKEN_SECRET=
BEARER_TOKEN=
```

Your access token must belong to the account whose tweets will be deleted, and the application must have write permission.

## Add the X archive

1. Request and download your account archive from X.
2. Locate the archive file usually found under `data/tweets.js`.
3. Copy it to this project's `data/tweets.js` path.

The archive and `.env` are ignored by Git because they contain private data.

## Run

```bash
python src/main.py
```

Menu options:

```text
[1] Statistics
[2] List Tweets
[3] Delete by Date
[4] Delete older than X days
[5] Toggle Dry Run
[0] Exit
```

### Safety model

Dry Run starts enabled. In this mode, the app performs the selection and writes preview entries to the log without calling the X API.

To delete for real:

1. Use option 5 and confirm that you want to disable Dry Run.
2. Select tweets using option 3 or 4.
3. Type `DELETE` exactly when prompted.

Deletion is irreversible.

## Tests

From the project root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Docker

Build:

```bash
docker build -t tweet-cleaner .
```

Run interactively while mounting credentials, archive and logs:

```bash
docker run --rm -it \
  --env-file .env \
  -v "$(pwd)/data:/app/data:ro" \
  -v "$(pwd)/logs:/app/logs" \
  tweet-cleaner
```

## Logs

Every preview, deletion, skipped item and API error is recorded in:

```text
logs/delete.log
```

Do not commit this file because it contains tweet identifiers.

## Important limitations

- The archive is a snapshot. Tweets created after the archive was generated will not appear.
- Tweets already deleted may return a not-found error.
- API access, permissions and limits are controlled by X and may change.
- Only tweets belonging to the authenticated account can be deleted.

## License

MIT License. See [LICENSE](LICENSE).
