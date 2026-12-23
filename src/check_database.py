from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect(ROOT / "data/processed/household.duckdb", read_only=True)

print("Johor 2024")
print(
    con.execute(
        """
        SELECT state, year, mean_household_income,
               mean_household_expenditure, expenditure_to_income_ratio
        FROM vw_state_kpis
        WHERE state = 'Johor' AND year = 2024
        """
    ).fetchall()
)

print("Malaysia growth 2019-2024")
print(
    con.execute(
        """
        SELECT *
        FROM vw_malaysia_growth
        WHERE start_year = 2019 AND end_year = 2024
        """
    ).fetchall()
)

print("Avg state growth 2019-2024")
print(
    con.execute(
        """
        SELECT *
        FROM vw_avg_state_growth
        WHERE start_year = 2019 AND end_year = 2024
        """
    ).fetchall()
)