from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "household.duckdb"


def main() -> None:
    income = pd.read_csv(ROOT / "data/raw/hh_income_state_yearFiltered.csv")
    income["year"] = pd.to_datetime(income["date"], format="%d-%m-%y").dt.year
    income = income[["state", "year", "income_mean", "income_median"]]

    expenditure = pd.read_csv(ROOT / "data/raw/hh_expenditure_state_mean.csv")
    expenditure = expenditure[
        ["state", "year", "mean_expenditure", "constituency_count"]
    ]

    malaysia = pd.read_csv(ROOT / "data/processed/fact_malaysia.csv")

    states = pd.DataFrame({"state": sorted(income["state"].unique())})
    years = pd.DataFrame({"year": [2019, 2022, 2024]})

    con = duckdb.connect(DB_PATH)
    con.execute((ROOT / "sql/01_create_tables.sql").read_text())
    con.execute((ROOT / "sql/02_create_views.sql").read_text())

    for table, frame in [
        ("dim_state", states),
        ("dim_year", years),
        ("fact_income", income),
        ("fact_state_expenditure", expenditure),
        ("fact_malaysia", malaysia),
    ]:
        con.register("stage", frame)
        con.execute(f"INSERT INTO {table} SELECT * FROM stage")
        con.unregister("stage")

    for table in [
        "dim_state",
        "dim_year",
        "fact_income",
        "fact_state_expenditure",
        "fact_malaysia",
    ]:
        count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(table, count)

    con.close()
    print("database built:", DB_PATH)


if __name__ == "__main__":
    main()

