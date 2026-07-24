# 🧹 Tweet Cleaner

A simple Python CLI application to safely delete old tweets using your **X (Twitter) archive** and the **X API**.

Instead of listing tweets through the X API (which may require paid API access), Tweet Cleaner reads your exported `tweets.js` archive locally, allowing you to filter and preview tweets before deleting them.

---

## ✨ Features

- 🔐 Authenticate with the X API
- 📦 Read tweets from the exported `tweets.js` archive
- 📊 Display tweet statistics
- 📋 List tweets
- 📅 Filter tweets by date
- ⏳ Filter tweets older than *X* days
- 👀 Dry Run mode (preview tweets before deletion)
- 🗑️ Delete selected tweets through the X API

---

## 🛠️ Technologies

- Python 3.12+
- Tweepy
- Rich
- Python Dotenv

---

## 📁 Project Structure

```text
tweet-cleaner/
│
├── data/
│   └── tweets.js
│
├── logs/
│   └── delete.log
│
├── src/
│   ├── cli/
│   ├── parsers/
│   ├── utils/
│   ├── config.py
│   ├── twitter_client.py
│   ├── tweet_service.py
│   └── main.py
│
├── tests/
│
├── .env.example
├── README.md
└── requirements.txt
```

---

## 🏗️ Architecture

```text
┌────────────────────────────┐
│ Export X Account Archive   │
└──────────────┬─────────────┘
               │
               ▼
        tweets.js (JSON)
               │
               ▼
      Tweet Cleaner (Python)
               │
      ┌────────┴─────────┐
      │                  │
      ▼                  ▼
 Show Statistics    Filter Tweets
      │                  │
      └────────┬─────────┘
               ▼
      Preview Deletion
               │
               ▼
      X API (delete_tweet)
```

---

## 🚀 Installation

```bash
git clone https://github.com/your-username/tweet-cleaner.git

cd tweet-cleaner

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

---

## ⚙️ Environment Variables

Create a `.env` file using `.env.example`:

```env
API_KEY=
API_SECRET=
ACCESS_TOKEN=
ACCESS_TOKEN_SECRET=
BEARER_TOKEN=
```

---

## ▶️ Running

```bash
python src/main.py
```

---

## 📌 Current Status

This project is under development.

Implemented:

- ✅ Authentication
- ✅ Rich CLI Interface
- ✅ Archive parser (`tweets.js`)
- ✅ Tweet statistics
- ✅ Tweet listing

Planned:

- ⏳ Delete by date
- ⏳ Delete older than *X* days
- ⏳ Dry Run
- ⏳ Tweet deletion

---

## 📄 License

This project is licensed under the MIT License.