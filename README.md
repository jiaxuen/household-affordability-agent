# Malaysia Household Affordability Insight Agent

A Power BI dashboard plus a governed AI agent that helps users get trusted answers to follow-up questions about Malaysia household income and expenditure, without waiting for an analyst to manually filter, calculate, and explain the data each time.

The dashboard is for monitoring and seeing the whole picture. The agent is for follow-up questions: which states need attention, how large the gap is, how a state compares with Malaysia overall, and what can safely be concluded from the data.

## Screenshots

### 1. Power BI — Malaysia overview

National income and expenditure KPIs for 2024 vs 2019, with state income-growth patterns on the map.

![Power BI — Malaysia](docs/screenshots/01_powerbi_malaysia.png)

### 2. Power BI — State analysis

State-level income, expenditure, growth, and affordability comparison for the selected period.

![Power BI — State](docs/screenshots/02_powerbi_state.png)

### 3. Agent — Ask

Users type a follow-up question in plain language. The agent answers from governed tools and shows the evidence behind the answer.

![Agent — Ask](docs/screenshots/03_agent_ask.png)

### 4. Agent — Briefing & Watchlist

Automatically generated briefing and watchlist of states where expenditure growth and affordability pressure need attention.

![Agent — Briefing & Watchlist](docs/screenshots/04_agent_briefing_watchlist.png)

### 5. Agent — BI Support

First-level BI support for common dashboard questions, such as KPI meanings, available years, and how to check a number.

![Agent — BI Support](docs/screenshots/05_agent_bi_support.png)

### 6. Databricks Genie

The same governed semantic views replicated in Databricks Unity Catalog, so Genie can answer follow-up questions by generating SQL over the views.

![Databricks Genie](docs/screenshots/06_databricks_genie.png)

## Goals

1. **Automated insight generation** — automatically generate comparisons, rankings, watchlists, and briefings so users get answers faster, without manually slicing the dashboard.
2. **Natural-language data exploration** — let users ask follow-up questions in plain language, not only use predefined dashboard views and slicers.
3. **Trusted and checkable answers** — show evidence, definitions, period, and caveats with every answer, and refuse unsupported forecasts or causal claims.

## How it works

```text
User types a question in Streamlit
→ LLM chooses one of 10 allowlisted tools (it does not calculate numbers itself)
→ Python tool queries governed DuckDB SQL views
→ Agent answers with evidence table, tool trace, and caveats
```

The agent does not scrape numbers from dashboard visuals. It queries the same governed data underneath the dashboard, through deterministic SQL/Python tools, with a metric registry that mirrors the Power BI measure definitions.

## What I built

- **Power BI**: multi-fact dimensional model with conformed state and year dimensions, a separate national-level fact table, and disconnected parameter tables for dynamic period/metric selection; DAX measures using `CALCULATE`, `REMOVEFILTERS`, `SELECTEDVALUE`, `VAR`, `DIVIDE`, and `AVERAGEX`; Power Query with a source-folder parameter.
- **SQL semantic layer**: DuckDB tables and views (`vw_state_kpis`, `vw_state_growth`, `vw_malaysia_kpis`, `vw_malaysia_growth`, `vw_avg_state_growth`) mirroring the DAX logic.
- **Metric registry**: 17 governed KPI definitions in `semantic/metric_registry.yaml`, each with formula, unit, caveats, and disallowed claims.
- **10 deterministic tools**: state KPIs, state comparison, ranking, benchmarking vs Malaysia, affordability-gap decomposition, mean vs median, CAGR, watchlist, data-coverage check, and briefing generation.
- **LLM agent**: OpenAI-compatible tool calling (Gemini free tier for this portfolio version; provider can be swapped via `.env`), with guardrails that refuse forecasts, causal-proof claims, unavailable years, and prompt/API-key requests.
- **Streamlit app**: Ask (free-text questions), Briefing & Watchlist, and first-level BI Support tabs.
- **Evaluation**: pytest suite plus 30 golden questions covering lookup, ranking, comparison, benchmark/decomposition, mean vs median/CAGR/watchlist, and refusal/ambiguity.
- **Databricks Genie replica**: the same three fact tables and five semantic views rebuilt in Unity Catalog (`workspace.household_affordability`), with table/column descriptions, Genie instructions, common questions, and example SQL so Genie uses the same KPI definitions instead of guessing formulas.

## Evaluation results

- 16 pytest tests passed (11 tool tests + 5 agent/guardrail tests).
- 30 golden questions: tool-selection checks passed for all 30, covering lookup, ranking, comparison, benchmark, watchlist, and refusal cases.
- Databricks Genie: 4 core questions (highest ratio, Penang vs Johor, Malaysia growth, watchlist) and 3 guardrail questions (2026 forecast, missing 2023 data, average-state vs Malaysia growth) answered correctly in manual testing.

## Example

> **Question:** Penang and Johor, which had more affordability pressure from 2019 to 2024?
>
> **Answer:** Penang. Its affordability gap was 8.23 percentage points (expenditure +25.96%, income +17.73%; expenditure-to-income ratio 58.41% → 62.50%), compared with Johor's 3.81pp gap (expenditure +22.17%, income +18.36%; ratio 54.63% → 56.38%).

## Limitations

- Only three observation years: 2019, 2022, 2024. No confident forecasting or causal claims.
- Values are nominal RM/month, not inflation-adjusted.
- Expenditure-to-income ratio is mean expenditure ÷ mean income (ratio of means), not the average household-level ratio.
- "Average state" growth is a simple unweighted average across states, not Malaysia national growth.
- No population data in this dataset; constituency count is not population.

## How to run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src\build_database.py
```

Create a `.env` file in the project root (never commit it):

```text
LLM_API_KEY=your_key_here
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-3.5-flash-lite
```

Then run the app and tests:

```powershell
python -m streamlit run app\streamlit_app.py
python -m pytest -q
python eval\evaluate_agent.py --sleep 8
```

## Project structure

```text
household-affordability-agent/
  README.md
  powerbi/          Power BI portfolio dashboard (.pbix)
  app/              Streamlit agent website
  src/              agent.py (LLM + tool calling), tools.py (10 tools), build_database.py
  sql/              table and view definitions
  semantic/         metric_registry.yaml (17 KPI definitions)
  eval/             golden_questions.csv (30 questions), evaluate_agent.py, results/
  databricks/       Unity Catalog view/description SQL, Genie instructions and example queries
  docs/screenshots/ dashboard, agent and Genie screenshots
  tests/            pytest suite
```
