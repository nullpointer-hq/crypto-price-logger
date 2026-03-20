import time
import logging
import requests
import yaml
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

CONFIG_FILE = "config.yaml"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def load_config() -> dict:
    with open(CONFIG_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(log_file: str) -> logging.Logger:
    logger = logging.getLogger("crypto-price-logger")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger


def get_prices(coins: list[str], currency: str) -> dict:
    ids = ",".join(coins)
    url = (
        f"https://api.coingecko.com/api/v3/simple/price"
        f"?ids={ids}&vs_currencies={currency}"
    )
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def build_row(prices: dict, coins: list[str], currency: str) -> list:
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    values = [prices.get(coin, {}).get(currency, "N/A") for coin in coins]
    return [timestamp] + values


def ensure_header(sheet, coins: list[str], currency: str) -> None:
    existing = sheet.get_all_values()
    if not existing:
        header = ["Timestamp (UTC)"] + [
            f"{coin.capitalize()} ({currency.upper()})" for coin in coins
        ]
        sheet.append_row(header)


def main():
    config = load_config()
    logger = setup_logging(config["log_file"])
    logger.info("Price logger starting")

    coins    = config["coins"]
    currency = config["currency"]
    interval = config["interval_seconds"]

    creds  = Credentials.from_service_account_file(config["credentials_file"], scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet  = client.open(config["sheet_name"]).sheet1

    ensure_header(sheet, coins, currency)
    logger.info("Connected to sheet: %s", config["sheet_name"])
    logger.info("Tracking: %s | Interval: %ds", ", ".join(c.capitalize() for c in coins), interval)

    while True:
        try:
            prices = get_prices(coins, currency)
            row    = build_row(prices, coins, currency)
            sheet.append_row(row)
            logger.info("Logged: %s", dict(zip(coins, row[1:])))
        except requests.exceptions.RequestException as e:
            logger.error("CoinGecko API error: %s", e)
        except gspread.exceptions.GSpreadException as e:
            logger.error("Google Sheets error: %s", e)
        except Exception as e:
            logger.error("Unexpected error: %s", e)

        time.sleep(interval)


if __name__ == "__main__":
    main()
