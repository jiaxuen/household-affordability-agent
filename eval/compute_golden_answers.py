import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.tools import (
    benchmark_vs_malaysia,
    calculate_cagr,
    compare_mean_vs_median,
    compare_states,
    decompose_affordability_gap,
    find_watchlist_states,
    get_state_kpis,
    rank_states,
)


def rm(value):
    return f"RM{value:,.0f}"


def pct(value):
    return f"{value * 100:.2f}%"


def pp(value):
    return f"{value:.2f}pp"


def ranked(rows, formatter):
    return "; ".join(
        f"{row['state']} {formatter(row['value'])}" for row in rows
    )


def growth_text(row):
    return (
        f"{row['state']} income {pct(row['income_growth_pct'])}, "
        f"expenditure {pct(row['expenditure_growth_pct'])}, "
        f"gap {pp(row['affordability_gap_pp'])}"
    )


answers = {}

answers["L1"] = rm(
    get_state_kpis("Selangor", 2024)["mean_household_income"]
)
answers["L4"] = rm(
    get_state_kpis("Johor", 2024)["mean_household_expenditure"]
)
answers["L5"] = pct(
    benchmark_vs_malaysia(year=2024)["malaysia_kpis"][
        "malaysia_expenditure_to_income_ratio"
    ]
)

answers["R1"] = ranked(
    rank_states("expenditure_to_income_ratio", year=2024, top_n=5), pct
)
answers["R2"] = ranked(
    rank_states(
        "mean_household_income", year=2024, top_n=5, ascending=True
    ),
    rm,
)
answers["R3"] = ranked(
    rank_states("mean_household_income", year=2024, top_n=5), rm
)
answers["R4"] = ranked(
    rank_states(
        "affordability_gap_pp",
        start_year=2019,
        end_year=2024,
        top_n=5,
    ),
    pp,
)
answers["R5"] = ranked(
    rank_states(
        "expenditure_to_income_ratio",
        year=2024,
        top_n=5,
        ascending=True,
    ),
    pct,
)

answers["C3"] = "; ".join(
    growth_text(row)
    for row in compare_states(["Johor", "Penang"], 2019, 2024)
)
answers["C4"] = "; ".join(
    growth_text(row)
    + f", 2024 ratio {pct(row['end_expenditure_to_income_ratio'])}"
    for row in compare_states(["Kelantan", "Melaka"], 2019, 2024)
)

selangor = benchmark_vs_malaysia(
    state="Selangor", start_year=2019, end_year=2024
)
answers["C5"] = (
    f"Selangor income {pct(selangor['state_growth']['income_growth_pct'])} "
    f"vs Malaysia {pct(selangor['malaysia_growth']['malaysia_income_growth_pct'])}"
)

kelantan = get_state_kpis("Kelantan", 2024)
answers["B2"] = (
    f"Kelantan mean income {rm(kelantan['mean_household_income'])}, "
    f"mean expenditure {rm(kelantan['mean_household_expenditure'])}, "
    f"ratio {pct(kelantan['expenditure_to_income_ratio'])}"
)

benchmark = benchmark_vs_malaysia(start_year=2019, end_year=2024)
answers["B3"] = (
    f"Malaysia expenditure "
    f"{pct(benchmark['malaysia_growth']['malaysia_expenditure_growth_pct'])} "
    f"vs avg state "
    f"{pct(benchmark['avg_state_growth']['avg_state_expenditure_growth_pct'])}"
)
answers["B4"] = growth_text(
    decompose_affordability_gap("Kedah", 2019, 2024)
)

johor = benchmark_vs_malaysia(
    state="Johor", year=2024, start_year=2019, end_year=2024
)
answers["B5"] = (
    growth_text(johor["state_growth"])
    + f"; Johor 2024 ratio {pct(johor['state_kpis']['expenditure_to_income_ratio'])}"
    + f"; Malaysia income {pct(johor['malaysia_growth']['malaysia_income_growth_pct'])}"
    + f", expenditure {pct(johor['malaysia_growth']['malaysia_expenditure_growth_pct'])}"
    + f", 2024 ratio {pct(johor['malaysia_kpis']['malaysia_expenditure_to_income_ratio'])}"
)

for qid, state in [("M1", "Selangor"), ("M4", "Kelantan")]:
    row = compare_mean_vs_median(state, 2024)
    answers[qid] = (
        f"{state} mean {rm(row['mean_household_income'])}, "
        f"median {rm(row['median_household_income'])}, "
        f"difference {rm(row['mean_minus_median_rm'])}"
    )

cagr = calculate_cagr("Kedah", 2019, 2024)
answers["M2"] = (
    f"Kedah income CAGR {pct(cagr['income_cagr_pct'])}, "
    f"expenditure CAGR {pct(cagr['expenditure_cagr_pct'])}"
)

answers["M3"] = "; ".join(
    f"{row['state']} {pp(row['affordability_gap_pp'])}"
    for row in find_watchlist_states(2019, 2024, gap_threshold_pp=10)
)
answers["M5"] = "; ".join(
    f"{row['state']} gap {pp(row['affordability_gap_pp'])}, "
    f"ratio {pct(row['end_expenditure_to_income_ratio'])}"
    for row in find_watchlist_states(
        2019, 2024, gap_threshold_pp=10, ratio_threshold_pct=65
    )
)

path = ROOT / "eval/golden_questions.csv"
frame = pd.read_csv(path).fillna("")
for qid, answer in answers.items():
    frame.loc[frame["id"] == qid, "expected_answer"] = answer
frame.to_csv(path, index=False)

for qid, answer in answers.items():
    print(qid, answer)
print("remaining TODO:", frame["expected_answer"].str.contains("TODO").sum())