import pytest

from src.tools import (
    benchmark_vs_malaysia,
    calculate_cagr,
    check_data_coverage,
    compare_mean_vs_median,
    compare_states,
    decompose_affordability_gap,
    find_watchlist_states,
    get_state_kpis,
    rank_states,
    generate_briefing
)

def test_get_johor_2024():
    row = get_state_kpis("Johor", 2024)
    assert row["mean_household_income"] == 9484
    assert row["mean_household_expenditure"] == pytest.approx(5347.5)


def test_penang_alias():
    row = get_state_kpis("Penang", 2024)
    assert row["state"] == "Pulau Pinang"


def test_kelantan_ratio_ranked_first():
    rows = rank_states(
        "expenditure_to_income_ratio", year=2024, top_n=5
    )
    assert rows[0]["state"] == "Kelantan"
    assert rows[0]["value"] == pytest.approx(0.716, abs=0.002)


def test_compare_kedah_selangor():
    rows = {
        row["state"]: row
        for row in compare_states(["Kedah", "Selangor"], 2019, 2024)
    }
    assert rows["Kedah"]["income_growth_pct"] == pytest.approx(
        0.049, abs=0.002
    )
    assert rows["Kedah"]["expenditure_growth_pct"] == pytest.approx(
        0.220, abs=0.002
    )
    assert rows["Selangor"]["income_growth_pct"] == pytest.approx(
        0.228, abs=0.002
    )


def test_missing_year_rejected():
    with pytest.raises(ValueError, match="not available"):
        get_state_kpis("Johor", 2023)

def test_benchmark_malaysia_growth():
    result = benchmark_vs_malaysia(start_year=2019, end_year=2024)
    assert result["malaysia_growth"]["malaysia_income_growth_pct"] == pytest.approx(
        0.1587, abs=0.001
    )
    assert result["avg_state_growth"]["avg_state_income_growth_pct"] == pytest.approx(
        0.1104, abs=0.001
    )


def test_decompose_kedah_gap():
    row = decompose_affordability_gap("Kedah", 2019, 2024)
    assert row["affordability_gap_pp"] == pytest.approx(17.1, abs=0.2)


def test_mean_vs_median_and_cagr():
    result = compare_mean_vs_median("Selangor", 2024)
    assert result["mean_household_income"] > result["median_household_income"]

    cagr = calculate_cagr("Kedah", 2019, 2024)
    assert cagr["expenditure_cagr_pct"] > cagr["income_cagr_pct"]


def test_watchlist_rules():
    rows = find_watchlist_states(
        2019, 2024, gap_threshold_pp=10, ratio_threshold_pct=65
    )
    assert rows
    assert all(row["affordability_gap_pp"] >= 10 for row in rows)
    assert all(row["end_expenditure_to_income_ratio"] > 0.65 for row in rows)


def test_data_coverage():
    result = check_data_coverage()
    assert result["available_years"] == [2019, 2022, 2024]
    assert result["states"] == 16
    assert result["fact_income_rows"] == 48

def test_generate_briefing():
    briefing = generate_briefing(2019, 2024)
    assert briefing["period"] == {"start_year": 2019, "end_year": 2024}
    assert len(briefing["highest_ratio_states"]) == 5
    assert len(briefing["largest_gap_states"]) == 5
    assert briefing["caveats"]