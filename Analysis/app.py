from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

import numpy as np

from database import (
    get_stock_data,
    get_available_tickers
)

from calculations import (
    calculate_all_periods,
    calculate_groups_analysis
)


app = Flask(__name__)


# ============================================================
# HELPERS
# ============================================================

def clean_value(value):

    if value is None:
        return None

    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.floating):

        if np.isnan(value):
            return None

        return float(value)

    if isinstance(value, float):

        if np.isnan(value):
            return None

        return value

    return value


def clean_dict(data):

    if isinstance(data, dict):

        return {
            key: clean_dict(value)
            for key, value in data.items()
        }

    if isinstance(data, list):

        return [
            clean_dict(value)
            for value in data
        ]

    return clean_value(data)


# ============================================================
# MAIN PAGE
# ============================================================

@app.route("/")
def index():

    try:

        tickers = get_available_tickers()

    except Exception as e:

        print(
            "Database error:",
            e
        )

        tickers = []

    return render_template(
        "index.html",
        tickers=tickers
    )


# ============================================================
# SINGLE ASSET
# ============================================================

@app.route(
    "/api/calculate",
    methods=["POST"]
)
def calculate():

    try:

        data = request.get_json()

        if not data:

            return jsonify({
                "error": "Пустой запрос."
            }), 400

        stock = (
            str(
                data.get(
                    "stock",
                    ""
                )
            )
            .strip()
            .upper()
        )

        benchmark = (
            str(
                data.get(
                    "benchmark",
                    ""
                )
            )
            .strip()
            .upper()
        )

        benchmark_move = data.get(
            "benchmark_move",
            0.01
        )

        asset_move = data.get(
            "asset_move"
        )

        try:

            benchmark_move = float(
                benchmark_move
            )

        except (
            TypeError,
            ValueError
        ):

            return jsonify({
                "error":
                    "Некорректное движение benchmark."
            }), 400

        try:

            asset_move = float(
                asset_move
            )

        except (
            TypeError,
            ValueError
        ):

            return jsonify({
                "error":
                    "Некорректное движение акции."
            }), 400

        if not stock:

            return jsonify({
                "error":
                    "Не указана акция."
            }), 400

        if not benchmark:

            return jsonify({
                "error":
                    "Не указан benchmark."
            }), 400

        if stock == benchmark:

            return jsonify({
                "error":
                    "Акции должны быть разными."
            }), 400

        df = get_stock_data(
            stock,
            benchmark
        )

        if df is None or df.empty:

            return jsonify({
                "error":
                    "Данные не найдены."
            }), 404

        results, prepared = (
            calculate_all_periods(
                df,
                stock,
                benchmark,
                benchmark_move=benchmark_move,
                asset_move=asset_move
            )
        )

        return jsonify({

            "stock":
                stock,

            "benchmark":
                benchmark,

            "benchmark_move":
                benchmark_move,

            "asset_move":
                asset_move,

            "results":
                clean_dict(
                    results
                ),

            "chart":
                []
        })

    except Exception as e:

        print(
            "Calculation error:",
            e
        )

        import traceback

        traceback.print_exc()

        return jsonify({
            "error":
                str(e)
        }), 500


# ============================================================
# GROUP ANALYSIS
# ============================================================

@app.route(
    "/api/calculate-groups",
    methods=["POST"]
)
def calculate_groups():

    try:

        data = request.get_json()

        if not data:

            return jsonify({
                "error":
                    "Пустой запрос."
            }), 400

        groups = data.get(
            "groups"
        )

        benchmark = data.get(
            "benchmark"
        )

        if not benchmark:

            benchmark = data.get(
                "reference"
            )

        period = (
            data.get(
                "period"
            )
            or
            "1y"
        )

        benchmark_move = data.get(
            "benchmark_move",
            0.01
        )

        asset_moves = data.get(
            "asset_moves",
            {}
        )

        try:

            benchmark_move = float(
                benchmark_move
            )

        except (
            TypeError,
            ValueError
        ):

            return jsonify({
                "error":
                    "Некорректное движение benchmark."
            }), 400

        if not groups:

            return jsonify({
                "error":
                    "Добавьте хотя бы одну группу."
            }), 400

        if not isinstance(
            groups,
            dict
        ):

            return jsonify({
                "error":
                    "groups должен быть объектом."
            }), 400

        if not benchmark:

            return jsonify({
                "error":
                    "Не указан Market Asset."
            }), 400

        benchmark = (
            str(benchmark)
            .strip()
            .upper()
        )

        # ====================================================
        # CLEAN GROUPS
        # ====================================================

        cleaned_groups = {}

        for group_name, tickers in (
            groups.items()
        ):

            if not isinstance(
                tickers,
                list
            ):
                continue

            clean_tickers = []

            for ticker in tickers:

                if not isinstance(
                    ticker,
                    str
                ):
                    continue

                ticker = (
                    ticker
                    .strip()
                    .upper()
                )

                if (
                    ticker
                    and
                    ticker not in clean_tickers
                ):

                    clean_tickers.append(
                        ticker
                    )

            if clean_tickers:

                name = (
                    str(group_name)
                    .strip()
                    or
                    "Group"
                )

                cleaned_groups[name] = (
                    clean_tickers
                )

        if not cleaned_groups:

            return jsonify({
                "error":
                    "Нет активов для анализа."
            }), 400

        # ====================================================
        # ALL TICKERS
        # ====================================================

        all_tickers = []

        for tickers in (
            cleaned_groups.values()
        ):

            for ticker in tickers:

                if ticker not in all_tickers:

                    all_tickers.append(
                        ticker
                    )

        if benchmark in all_tickers:

            return jsonify({
                "error":
                    "Market Asset не должен находиться среди анализируемых активов."
            }), 400

        all_symbols = list(
            dict.fromkeys(
                all_tickers +
                [benchmark]
            )
        )

        # ====================================================
        # DATABASE
        # ====================================================

        df = get_stock_data(
            *all_symbols
        )

        if df is None or df.empty:

            return jsonify({
                "error":
                    "Данные для активов не найдены."
            }), 404

        available = set(
            df["ticker"]
            .astype(str)
            .str.strip()
            .str.upper()
            .unique()
        )

        missing = [
            ticker
            for ticker in all_symbols
            if ticker not in available
        ]

        if missing:

            return jsonify({

                "error":
                    "Не найдены данные для: "
                    +
                    ", ".join(
                        missing
                    ),

                "missing":
                    missing
            }), 404

        # ====================================================
        # CLEAN USER MOVES
        # ====================================================

        if not isinstance(
            asset_moves,
            dict
        ):

            asset_moves = {}

        cleaned_asset_moves = {}

        for ticker, move in (
            asset_moves.items()
        ):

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

                cleaned_asset_moves[
                    ticker
                ] = move

        # ====================================================
        # CALCULATION
        # ====================================================

        analysis = (
            calculate_groups_analysis(

                df=df,

                groups=cleaned_groups,

                benchmark=benchmark,

                reference=benchmark,

                period=period,

                benchmark_move=benchmark_move,

                asset_moves=cleaned_asset_moves

            )
        )

        # ====================================================
        # RESPONSE
        # ====================================================

        response = {

            "groups":
                cleaned_groups,

            "benchmark":
                benchmark,

            "reference":
                benchmark,

            "benchmark_move":
                benchmark_move,

            "asset_moves":
                cleaned_asset_moves,

            "tickers":
                analysis.get(
                    "tickers",
                    all_tickers
                ),

            "period":
                analysis.get(
                    "period",
                    period
                ),

            "period_start":
                analysis.get(
                    "period_start"
                ),

            "period_end":
                analysis.get(
                    "period_end"
                ),

            "correlation":
                clean_dict(
                    analysis.get(
                        "correlation",
                        {}
                    )
                ),

            "beta":
                clean_dict(
                    analysis.get(
                        "beta",
                        {}
                    )
                ),

            "benchmark_beta":
                clean_dict(
                    analysis.get(
                        "benchmark_beta",
                        {}
                    )
                ),

            "expected_range":
                clean_dict(
                    analysis.get(
                        "expected_range",
                        {}
                    )
                ),

            "group_summary":
                clean_dict(
                    analysis.get(
                        "group_summary",
                        {}
                    )
                )
        }

        return jsonify(
            response
        )

    except Exception as e:

        print(
            "Group calculation error:",
            e
        )

        import traceback

        traceback.print_exc()

        return jsonify({
            "error":
                str(e)
        }), 500


# ============================================================
# TICKERS
# ============================================================

@app.route(
    "/api/tickers"
)
def tickers():

    try:

        return jsonify(
            get_available_tickers()
        )

    except Exception as e:

        return jsonify({
            "error":
                str(e)
        }), 500


# ============================================================
# SERVER
# ============================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=8000,
        debug=True
    )