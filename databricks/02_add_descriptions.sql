-- Malaysia Household Affordability: Unity Catalog descriptions for Genie
-- Run in Databricks SQL Editor after databricks/01_create_views.sql.

COMMENT ON SCHEMA workspace.household_affordability IS
'Governed Malaysia household income and expenditure data for 2019, 2022 and 2024. Values are nominal RM/month and are not inflation-adjusted. Use the vw_ semantic views for Genie questions.';

COMMENT ON TABLE workspace.household_affordability.fact_income IS
'State-year mean and median monthly household income for 16 states/federal territories in 2019, 2022 and 2024.';
COMMENT ON TABLE workspace.household_affordability.fact_state_expenditure IS
'State-year mean monthly household expenditure for 16 states/federal territories in 2019, 2022 and 2024.';
COMMENT ON TABLE workspace.household_affordability.fact_malaysia IS
'Malaysia national mean monthly household income and expenditure for 2019, 2022 and 2024. National values are not a simple average of state means.';

-- vw_state_kpis
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.state IS
'State or federal territory. Penang is stored as Pulau Pinang; Kuala Lumpur is W.P. Kuala Lumpur; Labuan is W.P. Labuan; Putrajaya is W.P. Putrajaya.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.year IS
'Observation year. Only 2019, 2022 and 2024 are available.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.mean_household_income IS
'Mean monthly household income in nominal RM/month. Synonyms: average household income, mean income.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.median_household_income IS
'Median monthly household income in nominal RM/month. Synonyms: median income, typical household income.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.mean_household_expenditure IS
'Mean monthly household expenditure in nominal RM/month. Synonyms: average household expenditure, mean expenditure, household spending.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.expenditure_to_income_ratio IS
'Mean household expenditure divided by mean household income, stored as a fraction (0.5638 = 56.38%). Ratio of means, not the average household-level ratio. Synonyms: E2I ratio, spending pressure, affordability pressure.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_kpis.expenditure_to_median_income_ratio IS
'Mean household expenditure divided by median household income, stored as a fraction. Mixes mean expenditure with median income; interpret carefully.';

-- vw_state_growth
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.state IS
'State or federal territory. Penang is stored as Pulau Pinang.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.start_year IS
'Start observation year. Only 2019, 2022 and 2024 are available.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.end_year IS
'End observation year. Only 2019, 2022 and 2024 are available.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.income_growth_pct IS
'Total percentage change in mean household income from start_year to end_year, stored as a fraction (0.1587 = 15.87%). Nominal growth, not annual growth.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.expenditure_growth_pct IS
'Total percentage change in mean household expenditure from start_year to end_year, stored as a fraction. Nominal growth, not annual growth.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.affordability_gap_pp IS
'Expenditure growth minus income growth, in percentage points. Positive means expenditure grew faster than income. Synonyms: growth gap, affordability pressure gap.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.income_cagr_pct IS
'Compound annual growth rate of mean household income from start_year to end_year, stored as a fraction. Annualised from two observation years.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.expenditure_cagr_pct IS
'Compound annual growth rate of mean household expenditure from start_year to end_year, stored as a fraction. Annualised from two observation years.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.start_expenditure_to_income_ratio IS
'Expenditure-to-income ratio in start_year, stored as a fraction. Ratio of means.';
COMMENT ON COLUMN workspace.household_affordability.vw_state_growth.end_expenditure_to_income_ratio IS
'Expenditure-to-income ratio in end_year, stored as a fraction. Ratio of means.';

-- vw_malaysia_kpis
COMMENT ON COLUMN workspace.household_affordability.vw_malaysia_kpis.year IS
'Observation year. Only 2019, 2022 and 2024 are available.';
COMMENT ON COLUMN workspace.household_affordability.vw_malaysia_kpis.malaysia_mean_household_income IS
'Malaysia national mean monthly household income in nominal RM/month. Not a simple average of state means.';
COMMENT ON COLUMN workspace.household_affordability.vw_malaysia_kpis.malaysia_mean_household_expenditure IS
'Malaysia national mean monthly household expenditure in nominal RM/month. Not a simple average of state means.';
COMMENT ON COLUMN workspace.household_affordability.vw_malaysia_kpis.malaysia_expenditure_to_income_ratio IS
'Malaysia national mean expenditure divided by national mean income, stored as a fraction. Ratio of national means.';

-- vw_malaysia_growth
COMMENT ON COLUMN workspace.household_affordability.vw_malaysia_growth.malaysia_income_growth_pct IS
'Total percentage change in Malaysia national mean household income from start_year to end_year, stored as a fraction. Do not confuse with average state income growth.';
COMMENT ON COLUMN workspace.household_affordability.vw_malaysia_growth.malaysia_expenditure_growth_pct IS
'Total percentage change in Malaysia national mean household expenditure from start_year to end_year, stored as a fraction. Do not confuse with average state expenditure growth.';

-- vw_avg_state_growth
COMMENT ON COLUMN workspace.household_affordability.vw_avg_state_growth.avg_state_income_growth_pct IS
'Simple unweighted average of state-level income growth across 16 states/federal territories, stored as a fraction. Not Malaysia national growth.';
COMMENT ON COLUMN workspace.household_affordability.vw_avg_state_growth.avg_state_expenditure_growth_pct IS
'Simple unweighted average of state-level expenditure growth across 16 states/federal territories, stored as a fraction. Not Malaysia national growth.';
COMMENT ON COLUMN workspace.household_affordability.vw_avg_state_growth.avg_state_affordability_gap_pp IS
'Simple unweighted average of state affordability gaps, in percentage points.';
