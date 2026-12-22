
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from flask import Flask, render_template

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "citibike_202401_teaching_raw.csv"
STATIC_DIR = BASE_DIR / "static"

DAYS = [
    "Понедельник", "Вторник", "Среда",
    "Четверг", "Пятница", "Суббота", "Воскресенье"
]


def create_charts():
    df = pd.read_csv(DATA_PATH)
    df["started_at"] = pd.to_datetime(df["started_at"], errors="coerce")
    df = df.dropna(subset=["started_at"])

    # Количество поездок по часам
    df["hour"] = df["started_at"].dt.hour
    hourly = df["hour"].value_counts().sort_index()

    plt.figure(figsize=(10, 5))
    plt.bar(hourly.index, hourly.values)
    plt.title("Количество поездок по часам")
    plt.xlabel("Час начала поездки")
    plt.ylabel("Количество поездок")
    plt.xticks(range(24))
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(STATIC_DIR / "hourly_rides.png")
    plt.close()

    # Количество поездок по дням недели
    df["day"] = df["started_at"].dt.dayofweek
    daily = df["day"].value_counts().reindex(range(7), fill_value=0)

    plt.figure(figsize=(10, 5))
    plt.plot(DAYS, daily.values, marker="o")
    plt.title("Количество поездок по дням недели")
    plt.xlabel("День недели")
    plt.ylabel("Количество поездок")
    plt.xticks(rotation=20)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(STATIC_DIR / "daily_rides.png")
    plt.close()


@app.route("/")
def index():
    create_charts()
    return render_template("index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
