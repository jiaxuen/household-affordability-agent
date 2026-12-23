DROP TABLE IF EXISTS fact_state_expenditure;
DROP TABLE IF EXISTS fact_income;
DROP TABLE IF EXISTS fact_malaysia;
DROP TABLE IF EXISTS dim_state;
DROP TABLE IF EXISTS dim_year;

CREATE TABLE dim_state (
    state VARCHAR PRIMARY KEY
);

CREATE TABLE dim_year (
    year INTEGER PRIMARY KEY CHECK (year IN (2019, 2022, 2024))
);

CREATE TABLE fact_income (
    state VARCHAR NOT NULL REFERENCES dim_state(state),
    year INTEGER NOT NULL REFERENCES dim_year(year),
    income_mean DOUBLE NOT NULL CHECK (income_mean > 0),
    income_median DOUBLE NOT NULL CHECK (income_median > 0),
    PRIMARY KEY (state, year)
);

CREATE TABLE fact_state_expenditure (
    state VARCHAR NOT NULL REFERENCES dim_state(state),
    year INTEGER NOT NULL REFERENCES dim_year(year),
    mean_expenditure DOUBLE NOT NULL CHECK (mean_expenditure > 0),
    constituency_count INTEGER NOT NULL CHECK (constituency_count > 0),
    PRIMARY KEY (state, year)
);

CREATE TABLE fact_malaysia (
    year INTEGER PRIMARY KEY REFERENCES dim_year(year),
    mean_income_malaysia DOUBLE NOT NULL CHECK (mean_income_malaysia > 0),
    mean_expenditure_malaysia DOUBLE NOT NULL CHECK (mean_expenditure_malaysia > 0)
);