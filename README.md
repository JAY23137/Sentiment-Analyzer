# Sentiment Analyzer

This is a beginner-friendly Streamlit app that uses Hugging Face's pretrained `distilbert-base-uncased-finetuned-sst-2-english` model to predict whether text is positive or negative and show a confidence score.

## Features

- **Real-time sentiment analysis** — Predict positive/negative sentiment with confidence scores
- **Sidebar examples** — 4 clickable example sentences for quick testing
- **Analysis history** — Track all past analyses in an interactive table
- **Confidence visualization** — Progress bar showing model confidence (0-100%)
- **Color-coded results** — Green badge for positive, red for negative
- **One-click history reset** — Clear all past analyses with a button

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this project to GitHub.
2. Sign in to Streamlit Community Cloud.
3. Select your repository and choose `app.py` as the entry point.
4. Deploy and wait for the app to build.

## What the app does

- Lets the user paste or type text
- Uses a pretrained Hugging Face sentiment pipeline
- Displays the sentiment label and confidence score
- Includes example sentences in the sidebar
- Maintains a history of all analyses during the session
