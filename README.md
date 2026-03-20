# crypto-price-logger

Fetches live cryptocurrency prices from the CoinGecko API and appends them to a Google Sheet on a set interval. Useful for building price history, feeding spreadsheet-based dashboards, or triggering downstream automations.

## What it does

Pulls prices for BTC, ETH, SOL, and ADA in USD every 5 minutes. Each snapshot is written as a timestamped row in a Google Sheet. The script runs until stopped and handles API or network errors without crashing.

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Google Sheets API credentials

1. Open [Google Cloud Console](https://console.cloud.google.com/) and create a new project
2. Enable the **Google Sheets API** and **Google Drive API**
3. Create a **Service Account** and download its JSON key file
4. Rename the file to `credentials.json` and place it in the project root
5. Open your Google Sheet, click Share, and add the service account email as an editor (the email is inside the JSON file)

### 3. Create the target sheet

Create a Google Sheet named exactly `Crypto Price Log`. The script writes the header row automatically on first run.

### 4. Run

```bash
python main.py
```

## Configuration

Edit the top section of `main.py` to change which coins are tracked, the currency, or the logging interval:

```python
COINS = ["bitcoin", "ethereum", "solana", "cardano"]
CURRENCY = "usd"
INTERVAL_SECONDS = 300
```

Coin IDs follow [CoinGecko's naming format](https://api.coingecko.com/api/v3/coins/list).

## Running continuously

For a server, `screen` or `tmux` keeps the process alive after disconnecting. A `systemd` service works for anything production-grade. On a local machine, a cron job is the lightest option.

## Notes

- CoinGecko's free tier supports 10-30 calls per minute. The 5-minute default interval uses roughly 0.003 calls per minute per coin.
- All timestamps are UTC.
- The script appends rows only. No existing data is modified.

---

Built by [NullPointer](https://nullpointer-consulting.netlify.app) · hire.nullpointer@proton.me
