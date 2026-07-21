# Customer Feedback Analyzer

A small full-stack Python project that analyzes customer reviews with OpenAI
structured output. Paste one review per line into the Streamlit interface and
the app will return a sentiment label, a score, and the main theme for each
review. Successful analyses are stored locally in SQLite.

## Features

- Analyze multiple customer reviews at once
- Return validated structured data: sentiment, score (1–5), and theme
- Save analyzed reviews to a local `feedback.db` SQLite database
- View previously saved reviews from the Streamlit interface

## Requirements

- Python 3.14 or newer
- An OpenAI API key
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

## Setup

1. Change into the project folder:

   ```bash
   cd project_feedback_analyzer
   ```

2. Install the dependencies:

   ```bash
   uv sync
   ```

3. Add an OpenAI API key to a `.env` file in the repository root:

   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

## Run the application

Start the FastAPI service in one terminal:

```bash
uv run fastapi dev api.py
```

Then start Streamlit in another terminal:

```bash
uv run streamlit run app.py
```

Open the local Streamlit URL shown in the terminal, paste reviews one per line,
and select **Analyze and save Report**.

## API

The Streamlit app sends each review to the FastAPI endpoint:

```http
POST /analyze
Content-Type: application/json

{"text": "The food was great but delivery was very late."}
```

Example response:

```json
{
  "label": "negative",
  "score": 2,
  "theme": "delivery"
}
```

By default, Streamlit expects the API at `http://127.0.0.1:8000/analyze`. To
use a different API URL, set `ANALYZER_API_URL` before starting Streamlit.

## Project structure

```text
project_feedback_analyzer/
├── api.py          # FastAPI endpoint and OpenAI analysis call
├── app.py          # Streamlit user interface
├── database.py     # SQLite initialization, saving, and history queries
├── feedback.db     # Created automatically after the app starts
└── pyproject.toml  # Project dependencies
```
