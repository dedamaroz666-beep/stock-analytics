import psycopg
import pandas as pd

from config import DB_CONFIG


def get_connection():
    return psycopg.connect(**DB_CONFIG)


# ============================================================
# STOCK DATA
# ============================================================

def get_stock_data(*tickers):
    """
    Получает исторические OHLC-данные
    для любого количества тикеров
    за последний доступный год.

    Пример:

        get_stock_data("AAPL", "MSFT")

    или:

        get_stock_data(
            "AAPL",
            "MSFT",
            "NVDA",
            "AMD",
            "QQQ"
        )

    Связь:

        ticker.id
            ↓
        daily.id_ticker
    """

    # --------------------------------------------------------
    # VALIDATE TICKERS
    # --------------------------------------------------------

    if not tickers:

        return pd.DataFrame()

    cleaned_tickers = []

    for ticker in tickers:

        if ticker is None:
            continue

        ticker = str(
            ticker
        ).upper().strip()

        if not ticker:
            continue

        if ticker not in cleaned_tickers:

            cleaned_tickers.append(
                ticker
            )

    if not cleaned_tickers:

        return pd.DataFrame()

    # --------------------------------------------------------
    # SQL
    # --------------------------------------------------------

    sql = """
        WITH selected_tickers AS (
            SELECT
                t.id,
                t.ticker
            FROM ticker t
            WHERE UPPER(t.ticker) = ANY(%s)
        ),

        max_date AS (
            SELECT
                MAX(d.date) AS last_date
            FROM daily d
            JOIN selected_tickers st
                ON st.id = d.id_ticker
        )

        SELECT
            st.ticker,
            d.date,
            d.open,
            d.high,
            d.low,
            d.close,
            d.volume,
            d.prev_close,
            d.gap,
            d.cls2cls

        FROM daily d

        JOIN selected_tickers st
            ON st.id = d.id_ticker

        CROSS JOIN max_date md

        WHERE d.date >= md.last_date - INTERVAL '1 year'
          AND d.date <= md.last_date

        ORDER BY
            d.date ASC,
            st.ticker ASC;
    """

    # --------------------------------------------------------
    # DATABASE QUERY
    # --------------------------------------------------------

    with get_connection() as conn:

        df = pd.read_sql(
            sql,
            conn,
            params=(cleaned_tickers,)
        )

    if df.empty:

        return df

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    df["date"] = pd.to_datetime(
        df["date"]
    )

    # --------------------------------------------------------
    # NUMERIC COLUMNS
    # --------------------------------------------------------

    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "volume",
        "prev_close",
        "gap",
        "cls2cls"
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # --------------------------------------------------------
    # CLEAN DATA
    # --------------------------------------------------------

    df = df.dropna(
        subset=[
            "ticker",
            "date",
            "close"
        ]
    )

    df["ticker"] = (
        df["ticker"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    return df


# ============================================================
# AVAILABLE TICKERS
# ============================================================

def get_available_tickers():
    """
    Получает список тикеров непосредственно
    из таблицы ticker.

    Не нужно искать их через daily.
    """

    sql = """
        SELECT
            t.ticker
        FROM ticker t
        WHERE t.ticker IS NOT NULL
        ORDER BY t.ticker;
    """

    with get_connection() as conn:

        df = pd.read_sql(
            sql,
            conn
        )

    return (
        df["ticker"]
        .dropna()
        .astype(str)
        .str.upper()
        .tolist()
    )


# ============================================================
# TICKER EXISTS
# ============================================================

def ticker_exists(ticker: str):
    """
    Проверяет существование тикера
    в таблице ticker.
    """

    if not ticker:
        return False

    sql = """
        SELECT EXISTS (
            SELECT 1
            FROM ticker
            WHERE UPPER(ticker) = %s
        );
    """

    with get_connection() as conn:

        result = conn.execute(
            sql,
            (
                ticker.upper().strip(),
            )
        ).fetchone()

    return result[0]