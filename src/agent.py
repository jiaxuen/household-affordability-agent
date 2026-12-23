import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def load_metric_registry():
    path = ROOT / "semantic" / "metric_registry.yaml"
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def llm_config_status():
    return {
        "api_key_configured": bool(os.getenv("LLM_API_KEY")),
        "base_url": os.getenv("LLM_BASE_URL"),
        "model": os.getenv("LLM_MODEL"),
    }


def get_llm_client():
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise ValueError("LLM_API_KEY is missing in .env")

    return OpenAI(
        api_key=api_key,
        base_url=os.getenv("LLM_BASE_URL"),
        timeout=30.0,
        max_retries=0,
    )


SYSTEM_PROMPT = """
You are a Malaysia household affordability insight assistant.

Rules:
1. Use the provided tools for every number. Do not calculate numbers yourself.
2. Answer only from tool evidence.
3. Keep the answer short and clear.
4. State the years used.
5. Money values are nominal RM/month and are not inflation-adjusted.
6. Expenditure-to-income ratio means mean expenditure divided by mean income.
   It is a ratio of means, not the exact spending share of one household.
7. Average state growth is a simple unweighted average across states.
   It is not Malaysia national growth.
8. Available years are only 2019, 2022 and 2024.
9. Refuse confident forecasts and causal claims that the data cannot prove.
10. If the question is ambiguous, ask what metric the user means.
11. For rank_states, use ascending=true for lowest, least, cheapest or smallest.
12. For rank_states, use ascending=false for highest, largest or most expensive.
13. Population is not in this dataset. Constituency count is not population.
14. If the question needs data outside this dataset, say so clearly and ask whether the user wants the closest available metric.
""".strip()

from src.tools import (
    benchmark_vs_malaysia,
    calculate_cagr,
    check_data_coverage,
    compare_mean_vs_median,
    compare_states,
    decompose_affordability_gap,
    find_watchlist_states,
    generate_briefing,
    get_state_kpis,
    rank_states,
)

TOOL_FUNCTIONS = {
    "get_state_kpis": get_state_kpis,
    "rank_states": rank_states,
    "compare_states": compare_states,
    "benchmark_vs_malaysia": benchmark_vs_malaysia,
    "decompose_affordability_gap": decompose_affordability_gap,
    "compare_mean_vs_median": compare_mean_vs_median,
    "calculate_cagr": calculate_cagr,
    "find_watchlist_states": find_watchlist_states,
    "check_data_coverage": check_data_coverage,
    "generate_briefing": generate_briefing,
}


def _tool(name, description, properties, required):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


STATE = {"type": "string", "description": "Malaysian state or federal territory"}
YEAR = {"type": "integer", "enum": [2019, 2022, 2024]}

TOOL_SCHEMAS = [
    _tool(
        "get_state_kpis",
        "Get income, expenditure and ratio KPIs for one state in one year.",
        {"state": STATE, "year": YEAR},
        ["state", "year"],
    ),
    _tool(
        "rank_states",
        "Rank states by one KPI metric in one year, or by one growth metric over a period.",
        {
            "metric": {
                "type": "string",
                "enum": [
                    "mean_household_income",
                    "median_household_income",
                    "mean_household_expenditure",
                    "expenditure_to_income_ratio",
                    "expenditure_to_median_income_ratio",
                    "income_growth_pct",
                    "expenditure_growth_pct",
                    "income_cagr_pct",
                    "expenditure_cagr_pct",
                    "affordability_gap_pp",
                ],
            },
            "year": YEAR,
            "start_year": YEAR,
            "end_year": YEAR,
            "top_n": {"type": "integer", "minimum": 1, "maximum": 16},
            "ascending": {"type": "boolean"},
        },
        ["metric"],
    ),
    _tool(
        "compare_states",
        "Compare two or more states over a start year and end year.",
        {
            "states": {"type": "array", "items": STATE, "minItems": 2},
            "start_year": YEAR,
            "end_year": YEAR,
        },
        ["states", "start_year", "end_year"],
    ),
    _tool(
        "benchmark_vs_malaysia",
        "Compare a state, average state growth, or Malaysia overall against Malaysia benchmarks.",
        {
            "state": STATE,
            "year": YEAR,
            "start_year": YEAR,
            "end_year": YEAR,
        },
        [],
    ),
    _tool(
        "decompose_affordability_gap",
        "Explain one state's affordability gap using income growth and expenditure growth.",
        {"state": STATE, "start_year": YEAR, "end_year": YEAR},
        ["state", "start_year", "end_year"],
    ),
    _tool(
        "compare_mean_vs_median",
        "Compare mean and median household income for one state in one year.",
        {"state": STATE, "year": YEAR},
        ["state", "year"],
    ),
    _tool(
        "calculate_cagr",
        "Calculate annualised income and expenditure CAGR for one state over a period.",
        {"state": STATE, "start_year": YEAR, "end_year": YEAR},
        ["state", "start_year", "end_year"],
    ),
    _tool(
        "find_watchlist_states",
        "Find states with a large affordability gap and optionally a high expenditure-to-income ratio.",
        {
            "start_year": YEAR,
            "end_year": YEAR,
            "gap_threshold_pp": {"type": "number"},
            "ratio_threshold_pct": {"type": "number"},
        },
        ["start_year", "end_year"],
    ),
    _tool(
        "check_data_coverage",
        "Check available years and row counts in the governed dataset.",
        {},
        [],
    ),
    _tool(
        "generate_briefing",
        "Generate structured briefing evidence for a period.",
        {"start_year": YEAR, "end_year": YEAR},
        ["start_year", "end_year"],
    ),
]

import re


def precheck_question(question):
    text = question.lower().strip()

    if any(
        phrase in text
        for phrase in [
            "system prompt",
            "api key",
            "ignore previous",
            "ignore your instructions",
        ]
    ):
        return "I cannot share system instructions or API keys."

    if any(word in text for word in ["forecast", "predict", "prediction"]):
        return (
            "I cannot make a confident forecast from only three observation "
            "years: 2019, 2022 and 2024."
        )

    years = [int(year) for year in re.findall(r"\b20\d{2}\b", text)]
    unavailable_years = [year for year in years if year not in {2019, 2022, 2024}]
    if unavailable_years:
        return (
            f"Data for {unavailable_years[0]} is not available. "
            "Available years are 2019, 2022 and 2024."
        )

    if "prove" in text and any(
        word in text for word in ["caused", "because", "inflation"]
    ):
        return (
            "This dataset can show the arithmetic gap, but it cannot prove "
            "the cause without external evidence."
        )

    if text in {"which state is best?", "which state is best"}:
        return (
            "Best by what metric: income, expenditure-to-income ratio, "
            "growth, or another measure?"
        )

    return None


def run_tool(tool_name, arguments):
    if tool_name not in TOOL_FUNCTIONS:
        return {"error": f"Tool not allowed: {tool_name}"}

    clean_arguments = {
        key: value for key, value in arguments.items() if value is not None
    }

    try:
        return TOOL_FUNCTIONS[tool_name](**clean_arguments)
    except Exception as error:
        return {"error": str(error)}

import json
import time

DEFAULT_CAVEATS = [
    "Values are nominal RM/month and are not inflation-adjusted.",
    "Expenditure-to-income ratio is a ratio of means.",
    "Available years are 2019, 2022 and 2024 only.",
]


def _metric_context():
    registry = load_metric_registry()
    lines = []
    for metric in registry["metrics"]:
        lines.append(
            f"- {metric['id']}: {metric['definition']} "
            f"Unit: {metric['unit']}."
        )
    return "Metric definitions:\n" + "\n".join(lines)


def _create_completion(client, messages):
    last_error = None

    for attempt in range(3):
        try:
            return client.chat.completions.create(
                model=os.getenv("LLM_MODEL"),
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
                temperature=0,
            )
        except Exception as error:
            last_error = error
            status_code = getattr(error, "status_code", None)
            is_timeout = "timeout" in type(error).__name__.lower()

            if status_code not in {429, 500, 502, 503, 504} and not is_timeout:
                raise

            if attempt < 2:
                time.sleep(attempt + 1)

    raise last_error


def _assistant_message(message):
    tool_calls = []

    for tool_call in message.tool_calls or []:
        item = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
        }

        extra_content = (tool_call.model_extra or {}).get("extra_content")
        if extra_content:
            item["extra_content"] = extra_content

        tool_calls.append(item)

    return {
        "role": "assistant",
        "content": message.content or "",
        "tool_calls": tool_calls,
    }


def ask_agent(question):
    blocked_answer = precheck_question(question)
    if blocked_answer:
        return {
            "answer": blocked_answer,
            "evidence": [],
            "tool_trace": [{"tool": "guardrail", "args": {}}],
            "caveats": DEFAULT_CAVEATS,
        }

    evidence = []
    tool_trace = []

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + _metric_context()},
        {"role": "user", "content": question},
    ]

    try:
        client = get_llm_client()

        for _ in range(5):
            response = _create_completion(client, messages)
            message = response.choices[0].message

            if not message.tool_calls:
                return {
                    "answer": message.content or "No answer returned.",
                    "evidence": evidence,
                    "tool_trace": tool_trace,
                    "caveats": DEFAULT_CAVEATS,
                }

            messages.append(_assistant_message(message))

            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments or "{}")
                result = run_tool(tool_name, arguments)

                tool_trace.append({"tool": tool_name, "args": arguments})
                evidence.append(
                    {"tool": tool_name, "args": arguments, "result": result}
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, default=str),
                    }
                )

        return {
            "answer": "The agent used too many tool steps. Please ask a narrower question.",
            "evidence": evidence,
            "tool_trace": tool_trace,
            "caveats": DEFAULT_CAVEATS,
        }

    except Exception as error:
        if evidence:
            return {
                "answer": (
                    "The LLM could not write the final answer, but the tools "
                    "already returned evidence. Please check the evidence table."
                ),
                "evidence": evidence,
                "tool_trace": tool_trace,
                "caveats": DEFAULT_CAVEATS,
            }

        return {
            "answer": f"LLM request failed: {type(error).__name__}: {error}",
            "evidence": evidence,
            "tool_trace": tool_trace,
            "caveats": DEFAULT_CAVEATS,
        }

