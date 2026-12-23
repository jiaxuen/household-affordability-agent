from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "household.duckdb"
AVAILABLE_YEARS = {2019, 2022, 2024}

STATE_ALIASES = {
    "penang": "Pulau Pinang",
    "pulau pinang": "Pulau Pinang",
    "kl": "W.P. Kuala Lumpur",
    "kuala lumpur": "W.P. Kuala Lumpur",
    "labuan": "W.P. Labuan",
    "putrajaya": "W.P. Putrajaya",
}

STATE_KPI_METRICS = {
    "mean_household_income",
    "median_household_income",
    "mean_household_expenditure",
    "expenditure_to_income_ratio",
    "expenditure_to_median_income_ratio",
}

STATE_GROWTH_METRICS = {
    "income_growth_pct",
    "expenditure_growth_pct",
    "income_cagr_pct",
    "expenditure_cagr_pct",
    "affordability_gap_pp",
}


def _connect():
    return duckdb.connect(DB_PATH, read_only=True)


def _rows(cursor) -> list[dict]:
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def normalise_state(state: str) -> str:
    return STATE_ALIASES.get(state.strip().lower(), state.strip())


def _check_year(year: int) -> None:
    if year not in AVAILABLE_YEARS:
        raise ValueError(
            f"Year {year} is not available. Available years: 2019, 2022, 2024."
        )


def _check_period(start_year: int, end_year: int) -> None:
    _check_year(start_year)
    _check_year(end_year)
    if end_year <= start_year:
        raise ValueError("end_year must be after start_year.")


def get_state_kpis(state: str, year: int) -> dict:
    _check_year(year)
    state = normalise_state(state)
    con = _connect()
    cursor = con.execute(
        "SELECT * FROM vw_state_kpis WHERE state = ? AND year = ?",
        [state, year],
    )
    rows = _rows(cursor)
    con.close()
    if not rows:
        raise ValueError(f"No data for state: {state}")
    return rows[0]


def rank_states(
    metric: str,
    year: int | None = None,
    start_year: int | None = None,
    end_year: int | None = None,
    top_n: int = 5,
    ascending: bool = False,
) -> list[dict]:
    if not 1 <= top_n <= 16:
        raise ValueError("top_n must be between 1 and 16.")

    direction = "ASC" if ascending else "DESC"
    con = _connect()

    if metric in STATE_KPI_METRICS:
        if year is None:
            raise ValueError("year is required for this metric.")
        _check_year(year)
        cursor = con.execute(
            f"""
            SELECT state, year, {metric} AS value
            FROM vw_state_kpis
            WHERE year = ?
            ORDER BY {metric} {direction}
            LIMIT ?
            """,
            [year, top_n],
        )
    elif metric in STATE_GROWTH_METRICS:
        if start_year is None or end_year is None:
            raise ValueError("start_year and end_year are required for this metric.")
        _check_period(start_year, end_year)
        cursor = con.execute(
            f"""
            SELECT state, start_year, end_year, {metric} AS value
            FROM vw_state_growth
            WHERE start_year = ? AND end_year = ?
            ORDER BY {metric} {direction}
            LIMIT ?
            """,
            [start_year, end_year, top_n],
        )
    else:
        con.close()
        raise ValueError(f"Metric is not allowlisted for ranking: {metric}")

    rows = _rows(cursor)
    con.close()
    return rows


def compare_states(
    states: list[str], start_year: int, end_year: int
) -> list[dict]:
    _check_period(start_year, end_year)
    states = [normalise_state(state) for state in states]
    placeholders = ", ".join("?" for _ in states)
    con = _connect()
    cursor = con.execute(
        f"""
        SELECT *
        FROM vw_state_growth
        WHERE state IN ({placeholders})
          AND start_year = ? AND end_year = ?
        ORDER BY state
        """,
        [*states, start_year, end_year],
    )
    rows = _rows(cursor)
    con.close()
    if len(rows) != len(states):
        raise ValueError("One or more states were not found.")
    return rows

def benchmark_vs_malaysia(
    state: str | None = None,
    year: int | None = None,
    start_year: int | None = None,
    end_year: int | None = None,
) -> dict:
    con = _connect()
    result = {}

    if year is not None:
        _check_year(year)
        result["malaysia_kpis"] = _rows(
            con.execute(
                "SELECT * FROM vw_malaysia_kpis WHERE year = ?", [year]
            )
        )[0]
        if state is not None:
            result["state_kpis"] = get_state_kpis(state, year)

    if start_year is not None and end_year is not None:
        _check_period(start_year, end_year)
        result["malaysia_growth"] = _rows(
            con.execute(
                """
                SELECT * FROM vw_malaysia_growth
                WHERE start_year = ? AND end_year = ?
                """,
                [start_year, end_year],
            )
        )[0]
        result["avg_state_growth"] = _rows(
            con.execute(
                """
                SELECT * FROM vw_avg_state_growth
                WHERE start_year = ? AND end_year = ?
                """,
                [start_year, end_year],
            )
        )[0]
        if state is not None:
            result["state_growth"] = compare_states(
                [state], start_year, end_year
            )[0]

    con.close()
    if not result:
        raise ValueError("Provide year, or start_year and end_year.")
    return result


def decompose_affordability_gap(
    state: str, start_year: int, end_year: int
) -> dict:
    return compare_states([state], start_year, end_year)[0]


def compare_mean_vs_median(state: str, year: int) -> dict:
    row = get_state_kpis(state, year)
    mean = row["mean_household_income"]
    median = row["median_household_income"]
    return {
        "state": row["state"],
        "year": year,
        "mean_household_income": mean,
        "median_household_income": median,
        "mean_minus_median_rm": mean - median,
        "mean_to_median_ratio": mean / median,
    }


def calculate_cagr(state: str, start_year: int, end_year: int) -> dict:
    row = compare_states([state], start_year, end_year)[0]
    return {
        "state": row["state"],
        "start_year": start_year,
        "end_year": end_year,
        "income_cagr_pct": row["income_cagr_pct"],
        "expenditure_cagr_pct": row["expenditure_cagr_pct"],
    }


def find_watchlist_states(
    start_year: int,
    end_year: int,
    gap_threshold_pp: float = 10,
    ratio_threshold_pct: float | None = None,
) -> list[dict]:
    _check_period(start_year, end_year)
    con = _connect()
    cursor = con.execute(
        """
        SELECT g.state, g.start_year, g.end_year,
               g.income_growth_pct, g.expenditure_growth_pct,
               g.affordability_gap_pp,
               g.end_expenditure_to_income_ratio
        FROM vw_state_growth g
        WHERE g.start_year = ? AND g.end_year = ?
          AND g.affordability_gap_pp >= ?
          AND (? IS NULL OR g.end_expenditure_to_income_ratio * 100 > ?)
        ORDER BY g.affordability_gap_pp DESC
        """,
        [
            start_year,
            end_year,
            gap_threshold_pp,
            ratio_threshold_pct,
            ratio_threshold_pct,
        ],
    )
    rows = _rows(cursor)
    con.close()
    return rows


def check_data_coverage() -> dict:
    con = _connect()
    result = {
        "available_years": sorted(AVAILABLE_YEARS),
        "states": con.execute(
            "SELECT COUNT(*) FROM dim_state"
        ).fetchone()[0],
        "fact_income_rows": con.execute(
            "SELECT COUNT(*) FROM fact_income"
        ).fetchone()[0],
        "fact_state_expenditure_rows": con.execute(
            "SELECT COUNT(*) FROM fact_state_expenditure"
        ).fetchone()[0],
        "fact_malaysia_rows": con.execute(
            "SELECT COUNT(*) FROM fact_malaysia"
        ).fetchone()[0],
    }
    con.close()
    return result

def generate_briefing(start_year: int = 2019, end_year: int = 2024) -> dict:
    _check_period(start_year, end_year)
    return {
        "period": {"start_year": start_year, "end_year": end_year},
        "benchmark": benchmark_vs_malaysia(
            start_year=start_year, end_year=end_year
        ),
        "highest_ratio_states": rank_states(
            "expenditure_to_income_ratio", year=end_year, top_n=5
        ),
        "largest_gap_states": rank_states(
            "affordability_gap_pp",
            start_year=start_year,
            end_year=end_year,
            top_n=5,
        ),
        "watchlist_states": find_watchlist_states(
            start_year,
            end_year,
            gap_threshold_pp=10,
            ratio_threshold_pct=65,
        ),
        "caveats": [
            "Values are nominal RM/month and not inflation-adjusted.",
            "Expenditure-to-income ratio is a ratio of means.",
            "Avg State growth is an unweighted average across states.",
            "Arithmetic gaps do not prove causation.",
        ],
    }