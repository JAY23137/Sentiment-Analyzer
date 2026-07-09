import re

import streamlit as st
from transformers import pipeline

MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"
SAMPLE_SENTENCES = [
    "I loved this movie. The acting and story were both excellent.",
    "This app is frustrating and crashes every time I try to use it.",
    "The service was okay, but nothing about it stood out.",
    "What an amazing experience. I would happily recommend it to anyone.",
]


def apply_page_style() -> None:
    """Apply comprehensive theme styling with full switching for light and dark modes."""
    st.markdown(
        """
        <style>
        /* ===== CSS VARIABLES - Root Level ===== */
        :root {
            /* Full Dark-Blue Theme - deep navy surfaces with light,
               blue-tinted text and brighter accents for contrast */
            --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --primary-light: #8b9ff9;
            --success-color: #34d399;
            --danger-color: #f87171;
            --bg-primary: #16244d;
            --bg-secondary: #101b3a;
            --bg-main: #0a1124;
            --text-primary: #e6ecf8;
            --text-secondary: #9dabc7;
            --text-tertiary: #68789a;
            --border-color: #243358;
            --card-bg: rgba(22, 36, 77, 0.95);
            --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.45);
            --card-hover-shadow: 0 8px 32px rgba(139, 159, 249, 0.28);
        }

        /* Keep the same dark-blue palette under system dark mode
           so the theme never flips regardless of OS setting */
        @media (prefers-color-scheme: dark) {
            :root {
                --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                --primary-light: #8b9ff9;
                --success-color: #34d399;
                --danger-color: #f87171;
                --bg-primary: #16244d;
                --bg-secondary: #101b3a;
                --bg-main: #0a1124;
                --text-primary: #e6ecf8;
                --text-secondary: #9dabc7;
                --text-tertiary: #68789a;
                --border-color: #243358;
                --card-bg: rgba(22, 36, 77, 0.95);
                --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.45);
                --card-hover-shadow: 0 8px 32px rgba(139, 159, 249, 0.28);
            }
        }

        /* ===== UNIVERSAL BACKGROUND ===== */
        html, body {
            background: var(--bg-main) !important;
            color: var(--text-primary) !important;
        }

        .stApp, [data-testid="stAppViewContainer"] {
            background: var(--bg-main) !important;
            color: var(--text-primary) !important;
        }

        /* ===== ALL TEXT - Ensure visibility everywhere ===== */
        * {
            color: var(--text-primary) !important;
            transition: color 0.2s ease, background-color 0.2s ease !important;
        }

        h1, h2, h3, h4, h5, h6, p, span, label, div, li, a, button {
            color: var(--text-primary) !important;
        }

        /* ===== SIDEBAR ===== */
        div[data-testid="stSidebar"] {
            background: linear-gradient(180deg, var(--bg-primary) 0%, var(--bg-secondary) 100%) !important;
        }

        div[data-testid="stSidebar"] h2,
        div[data-testid="stSidebar"] h3,
        div[data-testid="stSidebar"] h4,
        div[data-testid="stSidebar"] h5,
        div[data-testid="stSidebar"] h6 {
            color: var(--text-primary) !important;
        }

        div[data-testid="stSidebar"] p,
        div[data-testid="stSidebar"] span {
            color: var(--text-secondary) !important;
        }

        div[data-testid="stSidebar"] button {
            background-color: var(--bg-primary) !important;
            color: var(--text-primary) !important;
            border-color: var(--border-color) !important;
            border-radius: 12px !important;
            border: 2px solid var(--border-color) !important;
            padding: 0.8rem 1rem !important;
            margin-bottom: 0.6rem !important;
            font-weight: 600 !important;
        }

        div[data-testid="stSidebar"] button:hover {
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
            border-color: var(--primary-light) !important;
            transform: translateY(-1px) !important;
        }

        /* ===== HERO SECTION ===== */
        .hero {
            padding: 2rem 2.5rem;
            border-radius: 24px;
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.04) 100%);
            border: 2px solid var(--border-color);
            box-shadow: var(--card-shadow);
            margin-bottom: 2rem;
        }

        .hero h1 {
            margin: 0 0 0.8rem 0;
            font-size: 2.8rem;
            font-weight: 900;
            background: var(--primary-gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .hero p {
            margin: 0;
            font-size: 1.1rem;
            color: var(--text-secondary);
            line-height: 1.6;
        }

        /* ===== TEXT AREA ===== */
        .stTextArea textarea,
        .stTextInput > div > div > input {
            background-color: var(--bg-primary) !important;
            color: var(--text-primary) !important;
            border-color: var(--border-color) !important;
            border-radius: 16px !important;
            border: 2px solid var(--border-color) !important;
            padding: 1rem !important;
        }

        .stTextArea textarea::placeholder,
        .stTextInput > div > div > input::placeholder {
            color: var(--text-tertiary) !important;
        }

        .stTextArea textarea:focus,
        .stTextInput > div > div > input:focus {
            border-color: var(--primary-light) !important;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important;
        }

        /* ===== BUTTONS ===== */
        .stButton button {
            background: var(--primary-gradient) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.9rem 2rem !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
        }

        .stButton button:hover {
            transform: translateY(-2px) !important;
        }

        /* ===== RESULT CARD ===== */
        .result-card {
            padding: 1.5rem;
            border-radius: 20px;
            border: 2px solid var(--border-color);
            background: var(--card-bg);
            box-shadow: var(--card-shadow);
            margin-top: 1.5rem;
        }

        .result-row {
            display: flex;
            align-items: center;
            gap: 1rem;
            flex-wrap: wrap;
            color: var(--text-primary);
        }

        /* ===== BADGES ===== */
        .sentiment-badge {
            display: inline-block;
            padding: 0.6rem 1.4rem;
            border-radius: 999px;
            color: white;
            font-weight: 800;
            font-size: 0.95rem;
            text-transform: uppercase;
        }

        .sentiment-badge[style*="background:#10b981"],
        .sentiment-badge[style*="background:#16a34a"],
        .sentiment-badge[style*="background:#34d399"] {
            background: linear-gradient(135deg, var(--success-color), #059669) !important;
        }

        .sentiment-badge[style*="background:#ef4444"],
        .sentiment-badge[style*="background:#dc2626"],
        .sentiment-badge[style*="background:#f87171"] {
            background: linear-gradient(135deg, var(--danger-color), #dc2626) !important;
        }

        /* ===== PROGRESS BAR ===== */
        .stProgress > div > div > div > div {
            background: var(--primary-gradient) !important;
            border-radius: 8px !important;
        }

        /* ===== TABLES ===== */
        [data-testid="stDataFrame"] {
            background: var(--card-bg) !important;
            border-radius: 12px !important;
            overflow: hidden !important;
        }

        [data-testid="stDataFrame"] thead {
            background: var(--primary-gradient) !important;
        }

        [data-testid="stDataFrame"] thead th {
            color: white !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            padding: 0.8rem !important;
        }

        [data-testid="stDataFrame"] tbody tr {
            border-bottom: 1px solid var(--border-color) !important;
            background: var(--card-bg) !important;
        }

        [data-testid="stDataFrame"] tbody tr:hover {
            background-color: rgba(102, 126, 234, 0.08) !important;
        }

        [data-testid="stDataFrame"] td {
            padding: 0.8rem !important;
            color: var(--text-primary) !important;
        }

        /* ===== DIVIDERS ===== */
        [data-testid="stDividerHorizontal"] {
            border-color: var(--border-color) !important;
            margin: 2rem 0 !important;
        }

        /* ===== METRICS ===== */
        .stMetric {
            background: var(--card-bg) !important;
            padding: 1.2rem !important;
            border-radius: 16px !important;
            border: 1px solid var(--border-color) !important;
            color: var(--text-primary) !important;
        }

        .stMetric label {
            color: var(--text-secondary) !important;
        }

        /* ===== INFO BLOCKS ===== */
        .stInfo, .stSuccess, .stWarning, .stError {
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%) !important;
            color: var(--text-primary) !important;
            border: 1px solid var(--border-color) !important;
            border-radius: 12px !important;
        }

        /* ===== INPUT FIELDS ===== */
        input, textarea, select {
            background-color: var(--bg-primary) !important;
            color: var(--text-primary) !important;
            border-color: var(--border-color) !important;
        }

        input::placeholder, textarea::placeholder, select::placeholder {
            color: var(--text-tertiary) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def normalize_label(label: str) -> str:
    return re.sub(r"[^A-Z]", "", label.upper())


@st.cache_resource(show_spinner=False)
def load_sentiment_model():
    return pipeline("sentiment-analysis", model=MODEL_NAME)


def set_example_text(example_text: str) -> None:
    st.session_state["input_text"] = example_text


def render_sidebar() -> None:
    with st.sidebar:
        st.header("About")
        st.write(
            "This app uses a pretrained Hugging Face DistilBERT model to predict whether text is positive or negative."
        )
        st.write(f"Model: {MODEL_NAME}")

        st.subheader("Example sentences")
        for sentence in SAMPLE_SENTENCES:
            if st.button(sentence, key=sentence, use_container_width=True):
                set_example_text(sentence)

        st.divider()
        st.write(
            "Deploy by pushing this project to GitHub and connecting it to Streamlit Community Cloud."
        )


def render_result(prediction, user_text: str) -> None:
    """Display sentiment analysis result and add to history."""
    label = normalize_label(prediction["label"])
    score = prediction["score"]

    # Determine color based on sentiment
    color = "#10b981" if label == "POSITIVE" else "#ef4444"

    with st.container(border=True, key="result_container"):
        st.markdown(
            f'<div class="result-card">'
            f'<div class="result-row">'
            f'<span class="sentiment-badge" style="background:{color}">{label}</span>'
            f'<span style="font-size: 1.1rem; font-weight: 600; color: var(--text-primary)">{score * 100:.1f}% confidence</span>'
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.progress(score, text=f"Confidence Score: {score:.2%}")

    # Add to history (keep last 10 entries)
    if "history" not in st.session_state:
        st.session_state["history"] = []

    truncated_text = user_text[:50] + ("..." if len(user_text) > 50 else "")
    st.session_state["history"].append({
        "Text": truncated_text,
        "Sentiment": label,
        "Confidence": f"{score * 100:.1f}%"
    })

    if len(st.session_state["history"]) > 10:
        st.session_state["history"].pop(0)


def main() -> None:
    # Page configuration
    st.set_page_config(
        page_title="Sentiment Analyzer",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Apply custom styling
    apply_page_style()

    # Initialize session state
    if "input_text" not in st.session_state:
        st.session_state["input_text"] = "I expected this product to be average, but it completely exceeded my expectations."
    if "history" not in st.session_state:
        st.session_state["history"] = []

    # Render sidebar
    render_sidebar()

    # Hero section
    st.markdown(
        """
        <div class="hero">
            <h1>🎭 Sentiment Analyzer</h1>
            <p>Paste or type text, then click Analyze to get a positive or negative sentiment prediction from a pretrained Hugging Face model.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Text input
    st.write("### Text to analyze")
    user_text = st.text_area(
        "Text to analyze",
        value=st.session_state["input_text"],
        placeholder="Write a review, message, or social post here...",
        height=120,
        label_visibility="collapsed",
    )

    # Analyze button
    if st.button("Analyze", use_container_width=True, type="primary"):
        if user_text.strip():
            with st.spinner("Analyzing sentiment..."):
                model = load_sentiment_model()
                prediction = model(user_text)[0]
                render_result(prediction, user_text)

    # Analysis history
    if st.session_state["history"]:
        st.divider()
        st.subheader("📊 Analysis History")
        
        col1, col2 = st.columns([4, 1])
        with col2:
            if st.button("Clear History", key="clear_history", use_container_width=True):
                st.session_state["history"] = []
                st.rerun()
        
        st.dataframe(
            st.session_state["history"],
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
