import numpy as np
import pandas as pd


# ============================================================
# PERIODS
# ============================================================

PERIODS = {
    "2w": 14,
    "1m": 30,
    "3m": 90,
    "6m": 180,
    "ytd": "YTD",
    "1y": 365,
}


# ============================================================
# PREPARE MULTI-ASSET RETURNS
# ============================================================

def prepare_multi_asset_returns(df, tickers):

    if df is None or df.empty:
        return pd.DataFrame()

    data = df.copy()

    data["ticker"] = (
        data["ticker"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    tickers = [
        str(t).strip().upper()
        for t in tickers
        if str(t).strip()
    ]

    data = data[
        data["ticker"].isin(tickers)
    ].copy()

    if data.empty:
        return pd.DataFrame()

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data["close"] = pd.to_numeric(
        data["close"],
        errors="coerce"
    )

    data = data.dropna(
        subset=[
            "date",
            "close"
        ]
    )

    data = data.sort_values(
        ["ticker", "date"]
    )

    # ========================================================
    # CLOSE-TO-CLOSE RETURNS
    # ========================================================

    data["return"] = (
        data
        .groupby("ticker")["close"]
        .pct_change()
    )

    returns = (
        data
        .pivot(
            index="date",
            columns="ticker",
            values="return"
        )
        .sort_index()
    )

    return returns


# ============================================================
# PEARSON CORRELATION
# ============================================================

def pearson_correlation(x, y):

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    mask = (
        np.isfinite(x)
        &
        np.isfinite(y)
    )

    x = x[mask]
    y = y[mask]

    if len(x) < 2:
        return np.nan

    x_mean = np.mean(x)
    y_mean = np.mean(y)

    numerator = np.sum(
        (x - x_mean) *
        (y - y_mean)
    )

    denominator = np.sqrt(
        np.sum(
            (x - x_mean) ** 2
        )
        *
        np.sum(
            (y - y_mean) ** 2
        )
    )

    if denominator == 0:
        return np.nan

    return float(
        numerator / denominator
    )


# ============================================================
# SAMPLE COVARIANCE
# ============================================================

def sample_covariance(x, y):

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    mask = (
        np.isfinite(x)
        &
        np.isfinite(y)
    )

    x = x[mask]
    y = y[mask]

    if len(x) < 2:
        return np.nan

    return float(
        np.sum(
            (x - np.mean(x)) *
            (y - np.mean(y))
        )
        /
        (len(x) - 1)
    )


# ============================================================
# SAMPLE VARIANCE
# ============================================================

def sample_variance(x):

    x = np.asarray(x, dtype=float)

    x = x[
        np.isfinite(x)
    ]

    if len(x) < 2:
        return np.nan

    return float(
        np.sum(
            (
                x -
                np.mean(x)
            ) ** 2
        )
        /
        (len(x) - 1)
    )


# ============================================================
# BETA
#
# Beta(A, B) =
# Cov(A, B) / Var(B)
# ============================================================

def calculate_beta(
    asset_returns,
    market_returns
):

    covariance = sample_covariance(
        asset_returns,
        market_returns
    )

    market_variance = sample_variance(
        market_returns
    )

    if (
        not np.isfinite(covariance)
        or
        not np.isfinite(market_variance)
        or
        market_variance == 0
    ):
        return np.nan

    return float(
        covariance /
        market_variance
    )


# ============================================================
# DAILY VOLATILITY
# ============================================================

def calculate_volatility(returns):

    returns = np.asarray(
        returns,
        dtype=float
    )

    returns = returns[
        np.isfinite(returns)
    ]

    if len(returns) < 2:
        return np.nan

    return float(
        np.std(
            returns,
            ddof=1
        )
    )


# ============================================================
# PERIOD SELECTION
# ============================================================

def select_period(
    returns,
    period
):

    if returns.empty:
        raise ValueError(
            "Нет данных для расчёта."
        )

    period = str(
        period or "1y"
    ).lower()

    if period not in PERIODS:
        raise ValueError(
            f"Неизвестный период: {period}"
        )

    last_date = returns.index.max()

    if period == "ytd":

        start_date = pd.Timestamp(
            year=last_date.year,
            month=1,
            day=1
        )

    else:

        days = PERIODS[period]

        start_date = (
            last_date
            -
            pd.Timedelta(
                days=days
            )
        )

    period_returns = returns[
        returns.index >= start_date
    ].copy()

    return (
        period_returns,
        start_date,
        last_date
    )


# ============================================================
# NORMALIZED MOVE
#
# Normalized asset move:
#
# Actual Asset Move / Beta
#
# Example:
#
# Market = +0.80%
# AFRM Beta = 2.25
# AFRM Actual = +1.80%
#
# Expected AFRM:
#
# 0.80% * 2.25 = 1.80%
#
# Normalized AFRM:
#
# 1.80% / 2.25 = 0.80%
#
# Таким образом актив приводится
# обратно к масштабу Market Asset.
# ============================================================

def calculate_normalized_move(
    actual_move,
    beta
):

    if (
        not np.isfinite(actual_move)
        or
        not np.isfinite(beta)
        or
        beta == 0
    ):
        return np.nan

    return float(
        actual_move / beta
    )


# ============================================================
# NORMALIZED DIFFERENCE
#
# Normalized Move - Market Move
#
# Example:
#
# Normalized Move = +0.80%
# Market Move     = +0.80%
#
# Difference      = 0.00%
# ============================================================

def calculate_normalized_difference(
    normalized_move,
    benchmark_move
):

    if (
        not np.isfinite(normalized_move)
        or
        not np.isfinite(benchmark_move)
    ):
        return np.nan

    return float(
        normalized_move -
        benchmark_move
    )


# ============================================================
# GROUP ANALYSIS
# ============================================================

def calculate_groups_analysis(
    df,
    groups,
    benchmark=None,
    period="1y",
    reference=None,
    benchmark_move=0.01,
    asset_moves=None
):

    # --------------------------------------------------------
    # SUPPORT benchmark / reference
    # --------------------------------------------------------

    if benchmark is None:
        benchmark = reference

    if benchmark is None:
        raise ValueError(
            "Не указан Market Asset."
        )

    benchmark = (
        str(benchmark)
        .strip()
        .upper()
    )

    # --------------------------------------------------------
    # BENCHMARK MOVE
    # --------------------------------------------------------

    try:

        benchmark_move = float(
            benchmark_move
        )

    except (
        TypeError,
        ValueError
    ):

        raise ValueError(
            "Некорректное движение benchmark."
        )

    if not np.isfinite(
        benchmark_move
    ):

        raise ValueError(
            "Benchmark Move должен быть числом."
        )

    # --------------------------------------------------------
    # ASSET MOVES
    # --------------------------------------------------------

    if asset_moves is None:
        asset_moves = {}

    cleaned_asset_moves = {}

    for ticker, move in asset_moves.items():

        ticker = (
            str(ticker)
            .strip()
            .upper()
        )

        try:

            move = float(move)

        except (
            TypeError,
            ValueError
        ):

            continue

        if np.isfinite(move):

            cleaned_asset_moves[ticker] = move

    # ========================================================
    # ALL TICKERS
    # ========================================================

    all_tickers = []

    for group_tickers in groups.values():

        for ticker in group_tickers:

            ticker = (
                str(ticker)
                .strip()
                .upper()
            )

            if (
                ticker
                and ticker not in all_tickers
            ):

                all_tickers.append(
                    ticker
                )

    if benchmark not in all_tickers:

        all_tickers.append(
            benchmark
        )

    # ========================================================
    # RETURNS
    # ========================================================

    returns = prepare_multi_asset_returns(
        df,
        all_tickers
    )

    if returns.empty:

        raise ValueError(
            "Не удалось получить доходности активов."
        )

    missing = [
        ticker
        for ticker in all_tickers
        if ticker not in returns.columns
    ]

    if missing:

        raise ValueError(
            "Нет данных для: "
            +
            ", ".join(missing)
        )

    # ========================================================
    # PERIOD
    # ========================================================

    period_returns, _, _ = select_period(
        returns,
        period
    )

    if period_returns.empty:

        raise ValueError(
            "Нет данных за выбранный период."
        )

    # ========================================================
    # CORRELATION MATRIX
    # ========================================================

    correlation = {}

    for ticker_a in all_tickers:

        correlation[ticker_a] = {}

        for ticker_b in all_tickers:

            pair = period_returns[
                [
                    ticker_a,
                    ticker_b
                ]
            ].dropna()

            if len(pair) < 2:

                value = np.nan

            else:

                value = pearson_correlation(
                    pair[ticker_a],
                    pair[ticker_b]
                )

            correlation[
                ticker_a
            ][
                ticker_b
            ] = value

    # ========================================================
    # BETA MATRIX
    # ========================================================

    beta = {}

    for ticker_a in all_tickers:

        beta[ticker_a] = {}

        for ticker_b in all_tickers:

            pair = period_returns[
                [
                    ticker_a,
                    ticker_b
                ]
            ].dropna()

            if len(pair) < 2:

                value = np.nan

            elif ticker_a == ticker_b:

                value = 1.0

            else:

                value = calculate_beta(
                    pair[ticker_a].to_numpy(),
                    pair[ticker_b].to_numpy()
                )

            beta[
                ticker_a
            ][
                ticker_b
            ] = value

    # ========================================================
    # BENCHMARK BETA
    # ========================================================

    benchmark_beta = {}

    for ticker in all_tickers:

        pair = period_returns[
            [
                ticker,
                benchmark
            ]
        ].dropna()

        if len(pair) < 2:

            benchmark_beta[ticker] = np.nan

        elif ticker == benchmark:

            benchmark_beta[ticker] = 1.0

        else:

            benchmark_beta[ticker] = calculate_beta(
                pair[ticker].to_numpy(),
                pair[benchmark].to_numpy()
            )

    # ========================================================
    # EXPECTED / NORMALIZED ANALYSIS
    # ========================================================

    expected_range = {}

    for ticker in all_tickers:

        pair = period_returns[
            [
                ticker,
                benchmark
            ]
        ].dropna()

        observations = len(pair)

        if observations < 2:

            expected_range[ticker] = {

                "beta": None,
                "actual_move": None,
                "expected_stock_move": None,
                "expected_return": None,
                "difference": None,

                "normalized_move": None,
                "normalized_difference": None,

                "volatility": None,
                "residual_volatility": None,

                "benchmark_move":
                    benchmark_move,

                "observations":
                    observations
            }

            continue

        asset = pair[
            ticker
        ].to_numpy(dtype=float)

        market = pair[
            benchmark
        ].to_numpy(dtype=float)

        # ----------------------------------------------------
        # BETA
        # ----------------------------------------------------

        if ticker == benchmark:

            beta_value = 1.0

        else:

            beta_value = calculate_beta(
                asset,
                market
            )

        # ----------------------------------------------------
        # VOLATILITY
        # ----------------------------------------------------

        volatility = calculate_volatility(
            asset
        )

        # ----------------------------------------------------
        # EXPECTED STOCK MOVE
        #
        # Expected Stock Move =
        # Benchmark Move * Beta
        # ----------------------------------------------------

        if np.isfinite(beta_value):

            expected_stock_move = (
                benchmark_move
                *
                beta_value
            )

        else:

            expected_stock_move = np.nan

        # ----------------------------------------------------
        # ACTUAL MOVE
        # ----------------------------------------------------

        if ticker == benchmark:

            actual_move = benchmark_move

        else:

            actual_move = (
                cleaned_asset_moves.get(
                    ticker,
                    np.nan
                )
            )

        # ----------------------------------------------------
        # ACTUAL VS EXPECTED
        # ----------------------------------------------------

        if (
            np.isfinite(actual_move)
            and
            np.isfinite(expected_stock_move)
        ):

            difference = (
                actual_move
                -
                expected_stock_move
            )

        else:

            difference = np.nan

        # ----------------------------------------------------
        # NORMALIZED MOVE
        #
        # Actual Asset Move / Beta
        # ----------------------------------------------------

        normalized_move = calculate_normalized_move(
            actual_move,
            beta_value
        )

        # ----------------------------------------------------
        # NORMALIZED DIFFERENCE
        #
        # Normalized Asset Move - Market Move
        # ----------------------------------------------------

        normalized_difference = (
            calculate_normalized_difference(
                normalized_move,
                benchmark_move
            )
        )

        # ----------------------------------------------------
        # RESIDUAL VOLATILITY
        # ----------------------------------------------------

        if np.isfinite(beta_value):

            predicted = (
                beta_value
                *
                market
            )

            residuals = (
                asset
                -
                predicted
            )

            residual_volatility = float(
                np.std(
                    residuals,
                    ddof=1
                )
            )

        else:

            residual_volatility = np.nan

        # ----------------------------------------------------
        # SAVE
        # ----------------------------------------------------

        expected_range[ticker] = {

            "beta":
                (
                    float(beta_value)
                    if np.isfinite(beta_value)
                    else None
                ),

            "actual_move":
                (
                    float(actual_move)
                    if np.isfinite(actual_move)
                    else None
                ),

            "expected_stock_move":
                (
                    float(expected_stock_move)
                    if np.isfinite(
                        expected_stock_move
                    )
                    else None
                ),

            "expected_return":
                (
                    float(expected_stock_move)
                    if np.isfinite(
                        expected_stock_move
                    )
                    else None
                ),

            "difference":
                (
                    float(difference)
                    if np.isfinite(difference)
                    else None
                ),

            "normalized_move":
                (
                    float(normalized_move)
                    if np.isfinite(normalized_move)
                    else None
                ),

            "normalized_difference":
                (
                    float(normalized_difference)
                    if np.isfinite(
                        normalized_difference
                    )
                    else None
                ),

            "volatility":
                (
                    float(volatility)
                    if np.isfinite(volatility)
                    else None
                ),

            "residual_volatility":
                (
                    float(residual_volatility)
                    if np.isfinite(
                        residual_volatility
                    )
                    else None
                ),

            "benchmark_move":
                float(benchmark_move),

            "observations":
                observations
        }

    # ========================================================
    # GROUP SUMMARY
    # ========================================================

    group_summary = {}

    for group_name, tickers in groups.items():

        betas = []
        correlations = []

        for ticker in tickers:

            ticker = (
                str(ticker)
                .strip()
                .upper()
            )

            if ticker not in period_returns.columns:
                continue

            pair = period_returns[
                [
                    ticker,
                    benchmark
                ]
            ].dropna()

            if len(pair) < 2:
                continue

            if ticker == benchmark:

                b = 1.0

            else:

                b = calculate_beta(
                    pair[ticker],
                    pair[benchmark]
                )

            c = pearson_correlation(
                pair[ticker],
                pair[benchmark]
            )

            if np.isfinite(b):
                betas.append(b)

            if np.isfinite(c):
                correlations.append(c)

        group_summary[group_name] = {

            "average_beta":
                (
                    float(np.mean(betas))
                    if betas
                    else np.nan
                ),

            "average_correlation":
                (
                    float(np.mean(correlations))
                    if correlations
                    else np.nan
                ),

            "assets":
                len(tickers)
        }

    # ========================================================
    # RESULT
    # ========================================================

    return {

        "period":
            period,

        "period_start":
            period_returns.index.min()
            .strftime("%Y-%m-%d"),

        "period_end":
            period_returns.index.max()
            .strftime("%Y-%m-%d"),

        "correlation":
            correlation,

        "beta":
            beta,

        "benchmark_beta":
            benchmark_beta,

        "expected_range":
            expected_range,

        "group_summary":
            group_summary,

        "benchmark":
            benchmark,

        "benchmark_move":
            float(benchmark_move),

        "tickers":
            all_tickers
    }


# ============================================================
# COMPATIBILITY
# ============================================================

def calculate_all_periods(
    df,
    stock,
    benchmark,
    benchmark_move=0.01,
    asset_move=None
):

    results = {}

    stock = (
        str(stock)
        .strip()
        .upper()
    )

    for period in PERIODS:

        try:

            analysis = calculate_groups_analysis(

                df,

                {
                    "Analysis": [
                        stock
                    ]
                },

                benchmark=benchmark,

                period=period,

                benchmark_move=benchmark_move,

                asset_moves={
                    stock: asset_move
                }
                if asset_move is not None
                else {}

            )

            item = (
                analysis[
                    "expected_range"
                ]
                .get(
                    stock,
                    {}
                )
            )

            results[period] = {

                "correlation":
                    analysis[
                        "correlation"
                    ]
                    .get(
                        stock,
                        {}
                    )
                    .get(
                        str(benchmark).upper(),
                        np.nan
                    ),

                "beta":
                    item.get(
                        "beta",
                        np.nan
                    ),

                "actual_move":
                    item.get(
                        "actual_move",
                        np.nan
                    ),

                "expected_return":
                    item.get(
                        "expected_return",
                        np.nan
                    ),

                "expected_stock_move":
                    item.get(
                        "expected_stock_move",
                        np.nan
                    ),

                "difference":
                    item.get(
                        "difference",
                        np.nan
                    ),

                "normalized_move":
                    item.get(
                        "normalized_move",
                        np.nan
                    ),

                "normalized_difference":
                    item.get(
                        "normalized_difference",
                        np.nan
                    ),

                "volatility":
                    item.get(
                        "volatility",
                        np.nan
                    ),

                "benchmark_move":
                    item.get(
                        "benchmark_move",
                        benchmark_move
                    ),

                "observations":
                    item.get(
                        "observations",
                        0
                    ),

                "start_date":
                    analysis[
                        "period_start"
                    ],

                "end_date":
                    analysis[
                        "period_end"
                    ]
            }

        except Exception as e:

            print(
                f"Period {period} error:",
                e
            )

            results[period] = None

    return (
        results,
        pd.DataFrame()
    )