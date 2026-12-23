import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent import ask_agent, llm_config_status
from src.tools import find_watchlist_states, generate_briefing


st.set_page_config(
    page_title="Household Affordability Insight Agent",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 3rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Malaysia Household Affordability Insight Agent")
st.caption(
    "Ask follow-up questions about household income, expenditure "
    "and affordability. Answers are calculated by governed tools."
)

status = llm_config_status()
with st.sidebar:
    st.subheader("Agent status")
    st.write("Model:", status["model"])
    st.write("API key configured:", status["api_key_configured"])
    st.write("Available years: 2019, 2022, 2024")


def show_evidence(evidence):
    if not evidence:
        st.write("No tool evidence for this answer.")
        return

    for item in evidence:
        st.write(f"Tool: `{item['tool']}`")
        st.caption(f"Arguments: {item['args']}")

        result = item["result"]
        if isinstance(result, list):
            st.dataframe(pd.DataFrame(result), width="stretch")
        elif isinstance(result, dict):
            flat_result = {
                key: value
                for key, value in result.items()
                if not isinstance(value, (dict, list))
            }
            if flat_result:
                st.dataframe(
                    pd.DataFrame([flat_result]),
                    width="stretch",
                )
            with st.expander("Full evidence"):
                st.json(result)
        else:
            st.write(result)


ask_tab, briefing_tab, support_tab = st.tabs(
    ["Ask", "Briefing & Watchlist", "BI Support"]
)

with ask_tab:
    sample_questions = [
        "Penang and Johor, which had more affordability pressure from 2019 to 2024?",
        "Which five states had the highest expenditure-to-income ratio in 2024?",
        "Which states should I look at first if I care about high ratio and fast expenditure growth?",
        "Did Selangor income grow faster than Malaysia overall from 2019 to 2024?",
    ]

    selected_sample = st.selectbox(
        "Sample question (optional)",
        ["Type my own question"] + sample_questions,
    )

    default_question = (
        "" if selected_sample == "Type my own question" else selected_sample
    )

    question = st.text_area(
        "Your question",
        value=default_question,
        height=90,
        placeholder="Type your own question here...",
    )

    if st.button("Ask agent", type="primary"):
        if not question.strip():
            st.warning("Please type a question first.")
        else:
            with st.spinner("Asking the agent..."):
                result = ask_agent(question)

            st.subheader("Answer")
            st.markdown(result["answer"])

            st.subheader("Evidence")
            show_evidence(result["evidence"])

            st.subheader("Caveats")
            for caveat in result["caveats"]:
                st.write("-", caveat)

            with st.expander("Tool trace"):
                st.json(result["tool_trace"])

with briefing_tab:
    st.subheader("Automated briefing")
    st.write(
        "This page summarises where affordability pressure needs attention. "
        "It does not replace the Power BI dashboard for daily monitoring."
    )

    if st.button("Generate 2019-2024 briefing"):
        briefing = generate_briefing(2019, 2024)
        watchlist = find_watchlist_states(
            2019,
            2024,
            gap_threshold_pp=10,
            ratio_threshold_pct=65,
        )

        st.subheader("Watchlist states")
        st.write(
            "States with affordability gap above 10 percentage points "
            "and 2024 expenditure-to-income ratio above 65%."
        )
        st.dataframe(pd.DataFrame(watchlist), width="stretch")

        st.subheader("Briefing evidence")
        with st.expander("Full briefing data"):
            st.json(briefing)

        st.subheader("Caveats")
        for caveat in briefing.get("caveats", []):
            st.write("-", caveat)

with support_tab:
    st.subheader("First-level BI support")

    support_topic = st.selectbox(
        "What do you need help with?",
        [
            "What does expenditure-to-income ratio mean?",
            "What is affordability gap?",
            "Why is Malaysia growth different from average state growth?",
            "Which years are available?",
            "The dashboard number looks wrong. What should I check?",
        ],
    )

    support_answers = {
        "What does expenditure-to-income ratio mean?": (
            "It is mean household expenditure divided by mean household income. "
            "Example: 60% means mean expenditure is 60% of mean income. "
            "It is a ratio of means, not one household's exact spending share."
        ),
        "What is affordability gap?": (
            "Affordability gap = expenditure growth minus income growth, "
            "measured in percentage points. Positive means expenditure grew "
            "faster than income."
        ),
        "Why is Malaysia growth different from average state growth?": (
            "Malaysia growth uses national mean values. Average state growth "
            "gives every state equal weight, so small and large states count "
            "the same. They answer different questions."
        ),
        "Which years are available?": (
            "Only 2019, 2022 and 2024 are available in this governed dataset."
        ),
        "The dashboard number looks wrong. What should I check?": (
            "Check the selected state, comparison period, metric definition, "
            "and whether you are looking at Malaysia national growth or "
            "average state growth. If it still looks wrong, escalate with a "
            "screenshot and the selected filters."
        ),
    }

    st.info(support_answers[support_topic])