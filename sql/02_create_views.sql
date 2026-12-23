CREATE OR REPLACE VIEW vw_state_kpis AS
SELECT
    i.state,
    i.year,
    i.income_mean AS mean_household_income,
    i.income_median AS median_household_income,
    e.mean_expenditure AS mean_household_expenditure,
    e.mean_expenditure / i.income_mean AS expenditure_to_income_ratio,
    e.mean_expenditure / i.income_median AS expenditure_to_median_income_ratio,
    e.constituency_count
FROM fact_income i
JOIN fact_state_expenditure e
  ON e.state = i.state AND e.year = i.year;

CREATE OR REPLACE VIEW vw_state_growth AS
SELECT
    s.state,
    s.year AS start_year,
    e.year AS end_year,
    s.mean_household_income AS start_mean_household_income,
    e.mean_household_income AS end_mean_household_income,
    s.mean_household_expenditure AS start_mean_household_expenditure,
    e.mean_household_expenditure AS end_mean_household_expenditure,
    e.mean_household_income / s.mean_household_income - 1 AS income_growth_pct,
    e.mean_household_expenditure / s.mean_household_expenditure - 1 AS expenditure_growth_pct,
    POWER(e.mean_household_income / s.mean_household_income,
          1.0 / (e.year - s.year)) - 1 AS income_cagr_pct,
    POWER(e.mean_household_expenditure / s.mean_household_expenditure,
          1.0 / (e.year - s.year)) - 1 AS expenditure_cagr_pct,
    ((e.mean_household_expenditure / s.mean_household_expenditure - 1)
     - (e.mean_household_income / s.mean_household_income - 1)) * 100
        AS affordability_gap_pp,
    s.expenditure_to_income_ratio AS start_expenditure_to_income_ratio,
    e.expenditure_to_income_ratio AS end_expenditure_to_income_ratio
FROM vw_state_kpis s
JOIN vw_state_kpis e
  ON e.state = s.state AND e.year > s.year;

CREATE OR REPLACE VIEW vw_malaysia_kpis AS
SELECT
    year,
    mean_income_malaysia AS malaysia_mean_household_income,
    mean_expenditure_malaysia AS malaysia_mean_household_expenditure,
    mean_expenditure_malaysia / mean_income_malaysia
        AS malaysia_expenditure_to_income_ratio
FROM fact_malaysia;

CREATE OR REPLACE VIEW vw_malaysia_growth AS
SELECT
    s.year AS start_year,
    e.year AS end_year,
    e.malaysia_mean_household_income / s.malaysia_mean_household_income - 1
        AS malaysia_income_growth_pct,
    e.malaysia_mean_household_expenditure / s.malaysia_mean_household_expenditure - 1
        AS malaysia_expenditure_growth_pct
FROM vw_malaysia_kpis s
JOIN vw_malaysia_kpis e ON e.year > s.year;

CREATE OR REPLACE VIEW vw_avg_state_growth AS
SELECT
    start_year,
    end_year,
    AVG(income_growth_pct) AS avg_state_income_growth_pct,
    AVG(expenditure_growth_pct) AS avg_state_expenditure_growth_pct
FROM vw_state_growth
GROUP BY start_year, end_year;