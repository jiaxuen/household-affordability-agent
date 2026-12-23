-- Malaysia Household Affordability: Databricks semantic views
-- Run in Databricks SQL Editor with Serverless Starter Warehouse.
-- Ratios, growth and CAGR are stored as fractions (0.5638 = 56.38%).
-- Affordability gap is stored in percentage points.

CREATE OR REPLACE VIEW workspace.household_affordability.vw_state_kpis
COMMENT 'State-year household affordability KPIs for 2019, 2022 and 2024. Values are nominal RM/month. Expenditure-to-income ratio is mean expenditure divided by mean income (ratio of means).'
AS
SELECT
    i.state,
    i.year,
    CAST(i.income_mean AS DOUBLE) AS mean_household_income,
    CAST(i.income_median AS DOUBLE) AS median_household_income,
    CAST(e.mean_expenditure AS DOUBLE) AS mean_household_expenditure,
    CAST(e.mean_expenditure AS DOUBLE) / CAST(i.income_mean AS DOUBLE)
        AS expenditure_to_income_ratio,
    CAST(e.mean_expenditure AS DOUBLE) / CAST(i.income_median AS DOUBLE)
        AS expenditure_to_median_income_ratio
FROM workspace.household_affordability.fact_income i
INNER JOIN workspace.household_affordability.fact_state_expenditure e
    ON i.state = e.state
    AND i.year = e.year;

CREATE OR REPLACE VIEW workspace.household_affordability.vw_state_growth
COMMENT 'State growth between two available observation years (2019, 2022, 2024). Growth and CAGR are fractions. Affordability gap is expenditure growth minus income growth, in percentage points.'
AS
SELECT
    s.state,
    s.year AS start_year,
    e.year AS end_year,
    s.mean_household_income AS start_mean_household_income,
    e.mean_household_income AS end_mean_household_income,
    s.mean_household_expenditure AS start_mean_household_expenditure,
    e.mean_household_expenditure AS end_mean_household_expenditure,
    e.mean_household_income / s.mean_household_income - 1
        AS income_growth_pct,
    e.mean_household_expenditure / s.mean_household_expenditure - 1
        AS expenditure_growth_pct,
    (
        (e.mean_household_expenditure / s.mean_household_expenditure - 1)
        - (e.mean_household_income / s.mean_household_income - 1)
    ) * 100 AS affordability_gap_pp,
    POWER(
        e.mean_household_income / s.mean_household_income,
        1.0 / (e.year - s.year)
    ) - 1 AS income_cagr_pct,
    POWER(
        e.mean_household_expenditure / s.mean_household_expenditure,
        1.0 / (e.year - s.year)
    ) - 1 AS expenditure_cagr_pct,
    s.expenditure_to_income_ratio AS start_expenditure_to_income_ratio,
    e.expenditure_to_income_ratio AS end_expenditure_to_income_ratio
FROM workspace.household_affordability.vw_state_kpis s
INNER JOIN workspace.household_affordability.vw_state_kpis e
    ON s.state = e.state
    AND s.year < e.year;

CREATE OR REPLACE VIEW workspace.household_affordability.vw_malaysia_kpis
COMMENT 'Malaysia national household affordability KPIs for 2019, 2022 and 2024. National values are not a simple average of state means. Values are nominal RM/month.'
AS
SELECT
    year,
    CAST(mean_income_malaysia AS DOUBLE) AS malaysia_mean_household_income,
    CAST(mean_expenditure_malaysia AS DOUBLE)
        AS malaysia_mean_household_expenditure,
    CAST(mean_expenditure_malaysia AS DOUBLE)
        / CAST(mean_income_malaysia AS DOUBLE)
        AS malaysia_expenditure_to_income_ratio
FROM workspace.household_affordability.fact_malaysia;

CREATE OR REPLACE VIEW workspace.household_affordability.vw_malaysia_growth
COMMENT 'Malaysia national growth between two available observation years (2019, 2022, 2024). Growth values are fractions.'
AS
SELECT
    s.year AS start_year,
    e.year AS end_year,
    s.malaysia_mean_household_income AS start_malaysia_mean_household_income,
    e.malaysia_mean_household_income AS end_malaysia_mean_household_income,
    s.malaysia_mean_household_expenditure
        AS start_malaysia_mean_household_expenditure,
    e.malaysia_mean_household_expenditure
        AS end_malaysia_mean_household_expenditure,
    e.malaysia_mean_household_income / s.malaysia_mean_household_income - 1
        AS malaysia_income_growth_pct,
    e.malaysia_mean_household_expenditure
        / s.malaysia_mean_household_expenditure - 1
        AS malaysia_expenditure_growth_pct
FROM workspace.household_affordability.vw_malaysia_kpis s
INNER JOIN workspace.household_affordability.vw_malaysia_kpis e
    ON s.year < e.year;

CREATE OR REPLACE VIEW workspace.household_affordability.vw_avg_state_growth
COMMENT 'Simple unweighted average of state-level growth across 16 states/federal territories. This is not Malaysia national growth. Growth values are fractions.'
AS
SELECT
    start_year,
    end_year,
    AVG(income_growth_pct) AS avg_state_income_growth_pct,
    AVG(expenditure_growth_pct) AS avg_state_expenditure_growth_pct,
    AVG(affordability_gap_pp) AS avg_state_affordability_gap_pp
FROM workspace.household_affordability.vw_state_growth
GROUP BY start_year, end_year;
