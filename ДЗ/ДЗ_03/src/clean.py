
# При подготовке проекта использовалась помощь искусственного интеллекта.

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

INPUT_FILE = RAW_DIR / "spy_weekly_raw_20261217_005201.csv"
OUTPUT_FILE = PROCESSED_DIR / "spy_weekly_clean.csv"
JOURNAL_FILE = PROCESSED_DIR / "cleaning_journal.csv"

PRICE_COLUMNS = [
    "open",
    "high",
    "low",
    "close",
    "adjusted_close",
]

NUMERIC_COLUMNS = PRICE_COLUMNS + [
    "volume",
    "dividend_amount",
]


def add_journal_entry(
    journal,
    field,
    rule,
    reason,
    rows_before,
    rows_after,
    potential_loss,
):
    """Добавляет запись в журнал проверок и очистки."""
    journal.append({
        "field": field,
        "rule": rule,
        "reason": reason,
        "rows_before": rows_before,
        "rows_after": rows_after,
        "potential_loss": potential_loss,
    })


def load_data():
    """Загружает исходный CSV-файл."""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Исходный файл не найден: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    print(f"Загружено строк: {len(df)}")

    return df


def clean_types(df, journal):
    """Преобразует поля в необходимые типы данных."""
    rows_before = len(df)

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Преобразуем volume в целочисленный тип,
    # только если все значения корректны.
    if (
        df["volume"].notna().all()
        and (df["volume"] % 1 == 0).all()
    ):
        df["volume"] = df["volume"].astype("int64")

    add_journal_entry(
        journal,
        "date и числовые поля",
        "Преобразование типов данных",
        "Для корректной работы проверок и дальнейшего анализа",
        rows_before,
        len(df),
        "Строки не удалялись",
    )

    return df


def diagnose_data(df, journal):
    """Проверяет пропуски, дубликаты и предметные ограничения."""
    rows_before = len(df)

    checks = [
        (
            "Все поля",
            "Проверка пропусков",
            "Необходимо оценить полноту исходных данных",
            df.isna().any(axis=1),
        ),
        (
            "Все поля",
            "Проверка полных дубликатов",
            "Полностью повторяющиеся строки не несут новой информации",
            df.duplicated(keep=False),
        ),
        (
            "date",
            "Проверка повторов бизнес-ключа",
            "Одна строка должна соответствовать одной неделе",
            df["date"].duplicated(keep=False),
        ),
        (
            "Ценовые поля",
            "Проверка положительности цен",
            "Цены финансового инструмента должны быть положительными",
            (df[PRICE_COLUMNS] <= 0).any(axis=1),
        ),
        (
            "open, high, low, close",
            "Проверка ограничений OHLC",
            "High не ниже Open и Close, Low не выше Open и Close",
            (
                (df["high"] < df[["open", "close"]].max(axis=1))
                | (df["low"] > df[["open", "close"]].min(axis=1))
                | (df["high"] < df["low"])
            ),
        ),
        (
            "volume",
            "Проверка объёма торгов",
            "Объём торгов должен быть положительным",
            df["volume"] <= 0,
        ),
        (
            "volume",
            "Проверка целочисленности объёма",
            "Объём торгов выражается целым числом акций",
            df["volume"] % 1 != 0,
        ),
        (
            "dividend_amount",
            "Проверка дивидендов",
            "Отрицательные значения дивидендов недопустимы",
            df["dividend_amount"] < 0,
        ),
        (
            "Числовые поля",
            "Проверка бесконечных значений",
            "Бесконечные значения недопустимы для анализа",
            ~np.isfinite(df[NUMERIC_COLUMNS]).all(axis=1),
        ),
    ]

    for field, rule, reason, condition in checks:
        affected_rows = int(condition.fillna(False).sum())

        add_journal_entry(
            journal,
            field,
            rule,
            reason,
            rows_before,
            rows_before,
            (
                f"Обнаружено нарушений: {affected_rows}; "
                "удаление не выполнялось"
            ),
        )


def remove_exact_duplicates(df, journal):
    """Удаляет только полностью совпадающие строки."""
    rows_before = len(df)

    df = df.drop_duplicates()

    rows_after = len(df)

    add_journal_entry(
        journal,
        "Все поля",
        "Удаление полных дубликатов",
        "Повторяющиеся строки не добавляют новых наблюдений",
        rows_before,
        rows_after,
        f"Удалено строк: {rows_before - rows_after}",
    )

    return df


def validate_data(df):
    """Проверяет итоговый набор данных."""
    assert not df.empty, (
        "Итоговый набор данных пустой"
    )

    assert df["date"].notna().all(), (
        "Обнаружены пропуски или некорректные даты"
    )

    assert df["date"].is_unique, (
        "Обнаружены повторы бизнес-ключа date"
    )

    assert df[NUMERIC_COLUMNS].notna().all().all(), (
        "Обнаружены пропуски в числовых полях"
    )

    assert (df[PRICE_COLUMNS] > 0).all().all(), (
        "Обнаружены неположительные цены"
    )

    assert (
        df["high"] >= df[["open", "close"]].max(axis=1)
    ).all(), "Нарушено ограничение high"

    assert (
        df["low"] <= df[["open", "close"]].min(axis=1)
    ).all(), "Нарушено ограничение low"

    assert (df["volume"] > 0).all(), (
        "Обнаружен неположительный объём торгов"
    )

    assert (df["dividend_amount"] >= 0).all(), (
        "Обнаружены отрицательные дивиденды"
    )

    assert np.isfinite(
        df[NUMERIC_COLUMNS].to_numpy()
    ).all(), (
        "Обнаружены бесконечные числовые значения"
    )

    assert df["volume"].dtype == "int64", (
        "Поле volume должно иметь тип int64"
    )

    print("Все проверки качества пройдены")


def save_outputs(df, journal):
    """Сохраняет очищенные данные и журнал проверок."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False)

    journal_df = pd.DataFrame(journal)
    journal_df.to_csv(JOURNAL_FILE, index=False)

    print(f"Очищенные данные сохранены: {OUTPUT_FILE}")
    print(f"Журнал очистки сохранён: {JOURNAL_FILE}")


def main():
    journal = []

    df = load_data()
    df = clean_types(df, journal)

    diagnose_data(df, journal)

    df = remove_exact_duplicates(df, journal)

    validate_data(df)

    save_outputs(df, journal)

    print(f"Итоговый размер данных: {df.shape}")


if __name__ == "__main__":
    main()
