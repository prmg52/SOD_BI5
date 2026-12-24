"""Конфигурация проекта анализа ETF SPY."""

import os

# Источник данных
CSV_PATH = os.getenv("DATA_FILE", "data/spy_weekly_clean.csv")

# Параметры графика
X_COLUMN = "date"
Y_COLUMN = "adjusted_close"
FILTER_COLUMN = "period"

# Категории фильтра
FILTER_OPTIONS = {
    "all": "Все периоды",
    "2007-2013": "2007–2013",
    "2014-2019": "2014–2019",
    "2020-2026": "2020–2026",
}

DEFAULT_FILTER = "all"

# Тип графика и агрегация
CHART_TYPE = "line"
AGGREGATION = "mean"
X_IS_DATE = True

# Подписи страницы
PAGE_TITLE = "SPY: динамика скорректированной цены"
PAGE_SUBTITLE = "Недельная динамика ETF SPY · 2007–2026"
FILTER_LABEL = "Выберите временной период"
X_LABEL = "Дата"
Y_LABEL = "Скорректированная цена, $"

# Источник данных
SOURCE_NOTE = (
    "Источник: Alpha Vantage; "
    "исторические недельные данные ETF SPY за 2007–2026 годы."
)
