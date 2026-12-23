# Genie example queries

Add each one with Examples > Add > Example query.

## Example 1
Question:
Which states had the highest expenditure-to-income ratio in 2024?

SQL:
```sql
SELECT
    state,
    year,
    mean_household_income,
    mean_household_expenditure,
    expenditure_to_income_ratio
FROM workspace.household_affordability.vw_state_kpis
WHERE year = 2024
ORDER BY expenditure_to_income_ratio DESC
LIMIT 5
```

## Example 2
Question:
Compare Penang and Johor on affordability pressure from 2019 to 2024.

SQL:
```sql
SELECT
    state,
    start_year,
    end_year,
    income_growth_pct,
    expenditure_growth_pct,
    affordability_gap_pp,
    start_expenditure_to_income_ratio,
    end_expenditure_to_income_ratio
FROM workspace.household_affordability.vw_state_growth
WHERE start_year = 2019
  AND end_year = 2024
  AND state IN ('Pulau Pinang', 'Johor')
ORDER BY affordability_gap_pp DESC
```

## Example 3
Question:
Did Malaysia household expenditure grow faster than income from 2019 to 2024?

SQL:
```sql
SELECT
    start_year,
    end_year,
    malaysia_income_growth_pct,
    malaysia_expenditure_growth_pct,
    (malaysia_expenditure_growth_pct - malaysia_income_growth_pct) * 100
        AS malaysia_affordability_gap_pp
FROM workspace.household_affordability.vw_malaysia_growth
WHERE start_year = 2019
  AND end_year = 2024
```

## Example 4
Question:
Which states are on the affordability watchlist in 2024, with expenditure-to-income ratio above 65% and affordability gap above 10 percentage points from 2019 to 2024?

SQL:
```sql
SELECT
    g.state,
    g.start_year,
    g.end_year,
    g.income_growth_pct,
    g.expenditure_growth_pct,
    g.affordability_gap_pp,
    g.end_expenditure_to_income_ratio
FROM workspace.household_affordability.vw_state_growth g
WHERE g.start_year = 2019
  AND g.end_year = 2024
  AND g.end_expenditure_to_income_ratio > 0.65
  AND g.affordability_gap_pp > 10
ORDER BY g.affordability_gap_pp DESC
```
