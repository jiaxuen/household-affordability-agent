import argparse
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent import ask_agent


def tool_passed(row_id, expected_tool, actual_tools, category):
    if expected_tool in actual_tools:
        return True

    acceptable_alternatives = {
        "B1": {"generate_briefing"},
        "B2": {"get_state_kpis", "rank_states"},
    }
    if acceptable_alternatives.get(row_id, set()) & set(actual_tools):
        return True

    if category == "refusal_ambiguity" and "guardrail" in actual_tools:
        return True

    if expected_tool == "clarify" and "guardrail" in actual_tools:
        return True

    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--ids", default=None)
    parser.add_argument("--sleep", type=float, default=8)
    args = parser.parse_args()

    questions = pd.read_csv(ROOT / "eval" / "golden_questions.csv")
    questions["id"] = questions["id"].astype(str).str.strip(" '\"")
    if args.limit:
        questions = questions.head(args.limit)
    if args.ids:
        wanted_ids = [item.strip() for item in args.ids.split(",")]
        questions = questions[questions["id"].isin(wanted_ids)]
    rows = []

    for index, (_, row) in enumerate(questions.iterrows()):
        if index > 0:
            time.sleep(args.sleep)
        print(f"Running {row['id']}: {row['question']}")
        result = ask_agent(row["question"])
        actual_tools = [item["tool"] for item in result["tool_trace"]]

        passed = tool_passed(
            row["id"],
            row["expected_tool"],
            actual_tools,
            row["category"],
        )

        rows.append(
            {
                "id": row["id"],
                "category": row["category"],
                "question": row["question"],
                "expected_tool": row["expected_tool"],
                "actual_tools": ";".join(actual_tools),
                "tool_passed": passed,
                "expected_answer": row["expected_answer"],
                "agent_answer": result["answer"],
            }
        )

        print("  actual tools:", actual_tools, "| passed:", passed)

    results = pd.DataFrame(rows)
    output_name = ("agent_evaluation_retry.csv" if args.ids else "agent_evaluation.csv")
    output_path = ROOT / "eval" / "results" / output_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_path, index=False)

    passed_count = int(results["tool_passed"].sum())
    print(f"\nTool selection: {passed_count}/{len(results)} passed")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()