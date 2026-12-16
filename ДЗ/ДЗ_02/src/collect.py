# При подготовке скрипта использовалась помощь ИИ
# Код проверен и адаптирован

import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# Загружаем API-ключ из .env
PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

API_URL = "https://" + "www.alphavantage.co/query"
SYMBOL = "SPY"
FUNCTION = "TIME_SERIES_WEEKLY_ADJUSTED"
MAX_RECORDS = 1000
TIMEOUT = 30


def get_api_key():
    """Получает API-ключ Alpha Vantage из переменных окружения."""
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    if not api_key:
        raise ValueError("API key not found. Check the .env file.")

    return api_key


def fetch_data():
    """Получает исторические данные SPY из Alpha Vantage API."""
    params = {
        "function": FUNCTION,
        "symbol": SYMBOL,
        "apikey": get_api_key()
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=TIMEOUT
        )
        response.raise_for_status()

    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out.")

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Network error: {error}")

    data = response.json()

    if "Error Message" in data:
        raise ValueError(data["Error Message"])

    if "Note" in data or "Information" in data:
        raise RuntimeError(
            data.get("Note") or data.get("Information")
        )

    time_series = data.get("Weekly Adjusted Time Series")

    if not time_series:
        raise ValueError("Expected time series not found in API response.")

    return time_series


def transform_data(time_series):
    """Преобразует JSON с историческими данными в DataFrame."""
    df = pd.DataFrame.from_dict(time_series, orient="index")

    df.index.name = "date"
    df = df.reset_index()

    df = df.rename(columns={
        "1. open": "open",
        "2. high": "high",
        "3. low": "low",
        "4. close": "close",
        "5. adjusted close": "adjusted_close",
        "6. volume": "volume",
        "7. dividend amount": "dividend_amount"
    })

    df["date"] = pd.to_datetime(df["date"])

    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "adjusted_close",
        "volume",
        "dividend_amount"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column])

    df = df.sort_values("date", ascending=False)
    df = df.head(MAX_RECORDS)

    return df


def save_raw(df):
    """Сохраняет сырой снимок в формате CSV."""
    output_dir = PROJECT_DIR / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"spy_weekly_raw_{timestamp}.csv"
    filepath = output_dir / filename

    df.to_csv(filepath, index=False)

    print(f"Raw snapshot saved: {filepath}")
    print(f"Number of records: {len(df)}")


def main():
    """Запускает полный процесс сбора и сохранения данных."""
    print("Starting SPY data collection...")

    time_series = fetch_data()
    df = transform_data(time_series)

    save_raw(df)

    print("Data collection completed successfully.")


if __name__ == "__main__":
    main()
