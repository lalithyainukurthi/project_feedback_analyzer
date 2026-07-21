"""Streamlit UI for analyzing and saving customer feedback."""

import os

import requests
import streamlit as st
from pydantic import BaseModel

from database import init_db, load_history, save_results


API_URL = os.getenv("ANALYZER_API_URL", "http://127.0.0.1:8000/analyze")


class Analysis(BaseModel):
    """The structured response returned by the FastAPI service."""

    label: str
    score: int
    theme: str


def analyze_review(review_text: str) -> Analysis:
    """Send one review to FastAPI and validate its structured response."""
    response = requests.post(API_URL, json={"text": review_text}, timeout=60)
    response.raise_for_status()
    return Analysis.model_validate(response.json())


init_db()


st.set_page_config(page_title="Customer Feedback Analyzer", page_icon="📝")

st.markdown(
    """
    <style>
    .block-container { max-width: 720px; padding-top: 2.6rem; }
    h1 { font-size: 2.15rem !important; margin-bottom: 0.25rem !important; }
    div[data-testid="stTextArea"] textarea {
        min-height: 165px;
        border: 1px solid #8f3c53;
        border-radius: 8px;
        background: #262630;
    }
    div[data-testid="stButton"] button {
        border-radius: 7px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📝 Customer Feedback Analyzer")
st.caption("Paste your customer reviews below, one review per line.")

reviews_text = st.text_area(
    "Reviews",
    placeholder=(
        "The food was delicious but the delivery took over an hour. Not happy.\n"
        "Amazing taste and the order arrived hot and early. Will order again!\n"
        "Prices have gone up too much for the same small portion."
    ),
    label_visibility="visible",
)

if st.button("Analyze and save Report", type="primary"):
    reviews = [line.strip() for line in reviews_text.splitlines() if line.strip()]

    if not reviews:
        st.warning("Enter at least one customer review.")
    else:
        results = []
        rows_to_save = []
        progress = st.progress(0, text="Analyzing customer feedback...")

        try:
            for index, review_text in enumerate(reviews, start=1):
                result = analyze_review(review_text)
                rows_to_save.append(
                    {
                        "review": review_text,
                        "label": result.label,
                        "score": result.score,
                        "theme": result.theme,
                    }
                )
                results.append(
                    {
                        "Review": review_text,
                        "Sentiment": result.label.title(),
                        "Score": f"{result.score}/5",
                        "Theme": result.theme.title(),
                    }
                )
                progress.progress(index / len(reviews), text="Analyzing customer feedback...")
        except Exception as error:
            progress.empty()
            st.error(
                "Could not analyze the reviews. Make sure the FastAPI service is running "
                f"at `{API_URL}`. Details: {error}"
            )
        else:
            progress.empty()
            save_results(rows_to_save)
            st.subheader("Analysis results")
            st.dataframe(results, use_container_width=True, hide_index=True)
            st.success(f"Saved {len(rows_to_save)} analyzed review(s) to the database.")

with st.expander("Saved review history"):
    saved_reviews = load_history()
    if saved_reviews:
        st.dataframe(
            [
                {
                    "Review": review,
                    "Sentiment": label.title(),
                    "Score": f"{score}/5",
                    "Theme": theme.title(),
                }
                for review, label, score, theme in saved_reviews
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("No analyzed reviews have been saved yet.")
