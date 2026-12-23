from src.agent import (
    TOOL_FUNCTIONS,
    TOOL_SCHEMAS,
    ask_agent,
    precheck_question,
    run_tool,
)


def test_tool_schemas_match_functions():
    schema_names = {
        schema["function"]["name"] for schema in TOOL_SCHEMAS
    }
    assert schema_names == set(TOOL_FUNCTIONS)
    assert len(schema_names) == 10


def test_forecast_is_blocked():
    answer = precheck_question("Forecast Kelantan income in 2026")
    assert "cannot make a confident forecast" in answer


def test_best_state_asks_clarification():
    answer = precheck_question("Which state is best?")
    assert "Best by what metric" in answer


def test_run_tool_rejects_unknown_tool():
    result = run_tool("delete_database", {})
    assert result == {"error": "Tool not allowed: delete_database"}


def test_ask_agent_blocks_forecast_without_llm():
    result = ask_agent("Forecast Kelantan income in 2026")
    assert result["tool_trace"] == [{"tool": "guardrail", "args": {}}]
    assert result["evidence"] == []