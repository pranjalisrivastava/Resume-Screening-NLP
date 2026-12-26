import streamlit as st
import pickle
import nltk
import re
import html
import base64
import textwrap
from pathlib import Path
from datetime import datetime
from collections import Counter

# Optional PDF reader
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

LOGO_PATH = Path(__file__).parent / "assets" / "resumatch-mark.png"
LOGO_DATA_URI = f"data:image/png;base64,{base64.b64encode(LOGO_PATH.read_bytes()).decode('ascii')}"

# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="Your Resume. Your Potential. Your Next Role.",
    page_icon=str(LOGO_PATH),
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ------------------------------------------------------------
# THEME / CSS
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --primary: #2454d6;
        --primary-dark: #1944b8;
        --accent: #39a879;
        --ink: #172033;
        --muted: #737b89;
        --surface: #ffffff;
        --page: #f7f6f3;
        --border: #e9e7e2;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: var(--page);
        color: var(--ink);
        font-family: "Times New Roman", Times, serif;
    }

    [data-testid="stAppViewContainer"] *,
    [data-testid="stAppViewContainer"] *::before,
    [data-testid="stAppViewContainer"] *::after {
        font-family: "Times New Roman", Times, serif !important;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"] {
        display: none;
    }

    [data-testid="stSidebar"] {
        display: none;
    }

    [data-testid="stSidebarCollapsedControl"] {
        display: none;
    }

    [data-testid="stMainBlockContainer"],
    .block-container {
        width: 100%;
        max-width: 1440px;
        box-sizing: border-box;
        margin: 0 auto;
        padding-top: 1.1rem;
        padding-left: clamp(16px, 3vw, 44px);
        padding-right: clamp(16px, 3vw, 44px);
        padding-bottom: 2rem;
    }

    .top-brand {
        display: flex;
        align-items: center;
        gap: 11px;
        min-height: 58px;
    }

    .top-brand-logo {
        width: 42px;
        height: 42px;
        object-fit: contain;
        display: block;
    }

    .top-brand-copy {
        display: flex;
        flex-direction: column;
        line-height: 1.2;
    }

    .top-brand-name {
        color: #182033;
        font-size: 19px;
        font-weight: 800;
    }

    .top-brand-caption {
        color: #667085;
        font-size: 12px;
        margin-top: 4px;
    }

    .top-actions {
        display: flex;
        min-height: 58px;
        flex-direction: column;
        align-items: flex-end;
        justify-content: center;
        gap: 8px;
    }

    .top-status {
        display: inline-block;
        white-space: nowrap;
        padding: 7px 12px;
        border-radius: 999px;
        background: #e8f6ee;
        color: #268355;
        font-size: 12px;
        font-weight: 700;
    }

    [data-testid="stRadio"] [role="radiogroup"] {
        display: flex;
        flex-wrap: nowrap;
        justify-content: center;
        gap: 5px;
        min-height: 62px;
        align-items: center;
        padding: 8px;
        border: 1px solid var(--border);
        border-radius: 999px;
        background: #ffffff;
    }

    div[data-testid="stHorizontalBlock"]:has(.top-brand) {
        position: relative;
        align-items: center;
    }

    div[data-testid="stHorizontalBlock"]:has(.top-brand) > div[data-testid="stColumn"]:has([data-testid="stRadio"]) {
        position: absolute !important;
        left: 50%;
        transform: translateX(-50%);
        width: clamp(520px, 42vw, 620px) !important;
        max-width: 620px;
        z-index: 5;
    }

    div[data-testid="stHorizontalBlock"]:has(.top-brand) > div[data-testid="stColumn"]:has(.top-actions) {
        margin-left: auto;
    }

    [data-testid="stRadio"] label {
        flex: 1 1 auto;
        text-align: center;
        padding: 10px 14px;
        border-radius: 999px;
        font-size: 14px;
        white-space: nowrap;
    }

    [data-testid="stRadioOption"] > div > div:first-child {
        display: none !important;
    }

    [data-testid="stRadio"] [role="radiogroup"] label,
    [data-testid="stRadio"] [role="radiogroup"] label * {
        color: #4d5665 !important;
        opacity: 1 !important;
    }

    [data-testid="stRadio"] label:has(input:checked) {
        background: #f0eee9;
        font-weight: 700;
    }

    [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
    [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) * {
        color: #182033 !important;
    }

    .hero {
        min-height: 150px;
        padding: 26px 8px 24px 0;
        color: var(--ink);
        margin-bottom: 14px;
        box-sizing: border-box;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .hero-kicker {
        display: inline-block;
        align-self: flex-start;
        color: #2454bb;
        background: #e9f0ff;
        border-radius: 999px;
        padding: 6px 11px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: .3px;
        margin-bottom: 10px;
    }

    .hero h1 {
        color: var(--ink);
        font-size: clamp(30px, 3vw, 38px);
        line-height: 1.15;
        margin: 0 0 9px 0;
        letter-spacing: -.8px;
    }

    .hero p {
        color: var(--muted);
        font-size: 16px;
        margin: 0;
        max-width: 780px;
        line-height: 1.6;
    }

    .accepted-files {
        display: inline-block;
        margin-top: 0;
        padding: 7px 11px;
        border: 1px solid var(--border);
        border-radius: 999px;
        background: #fff;
        color: #485366;
        font-size: 12px;
        white-space: nowrap;
    }

    .metric-card {
        background: white;
        border: 1px solid var(--border);
        border-radius: 13px;
        padding: 19px 20px;
        min-height: 120px;
        box-shadow: 0 4px 12px rgba(29, 36, 50, .025);
    }

    .metric-label {
        color: #596274;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: .4px;
    }

    .metric-value {
        color: #171d2b;
        font-size: 30px;
        font-weight: 800;
        margin-top: 8px;
        line-height: 1.2;
    }

    .metric-note {
        color: #697386;
        font-size: 13px;
        margin-top: 6px;
    }

    .section-title {
        color: #202838;
        font-size: 18px;
        font-weight: 800;
        margin: 10px 0 5px;
    }

    .section-subtitle {
        color: #667085;
        font-size: 12px;
        margin-bottom: 12px;
    }

    .info-card {
        background: white;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 4px 12px rgba(29, 36, 50, .025);
        height: 100%;
    }

    .info-card h3 {
        color: #283452;
        font-size: 16px;
        margin: 0 0 10px;
    }

    .info-card p {
        color: #7b86a1;
        font-size: 13px;
        line-height: 1.65;
        margin: 0;
    }

    .author-card {
        display: flex;
        min-height: 100px;
        align-items: center;
        justify-content: center;
        padding: 20px;
        border: 1px solid #e2e5f6;
        border-radius: 16px;
        background: #ffffff;
        box-shadow: 0 4px 12px rgba(29, 36, 50, .05);
        color: #283452;
        font-size: 20px;
        font-weight: 800;
        text-align: center;
    }

    .category-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
        margin-top: 8px;
    }

    .category-box {
        min-height: 58px;
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 10px 12px;
        border: 1px solid #e2e5f6;
        border-radius: 10px;
        background: #f7f8ff;
        color: #5147b6;
        font-size: 13px;
        font-weight: 700;
        box-shadow: 0 3px 8px rgba(29, 36, 50, .025);
        box-sizing: border-box;
    }

    .result-box {
        background: linear-gradient(135deg, #f0efff, #f9f7ff);
        border: 1px solid #ddd9ff;
        border-radius: 16px;
        padding: 22px 24px;
        margin: 12px 0 18px;
    }

    .result-label {
        color: #766bb9;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-size: 11px;
        font-weight: 800;
    }

    .result-category {
        color: #30296f;
        font-size: 27px;
        font-weight: 800;
        margin-top: 8px;
    }

    .app-footer {
        text-align: center;
        color: #667085;
        font-size: 13px;
        padding: 30px 10px 15px;
        line-height: 1.8;
    }

    .dashboard-panel-anchor {
        display: none;
    }

    div[data-testid="stColumn"]:has(.dashboard-panel-anchor) {
        background: #ffffff;
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 20px 21px;
        box-shadow: 0 4px 12px rgba(29, 36, 50, .025);
    }

    .dashboard-section-space {
        height: 14px;
    }

    .panel-title {
        color: #202838;
        font-size: 17px;
        font-weight: 800;
        margin: 0 0 12px;
    }

    .process-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        margin-bottom: 12px;
    }

    .process-engine {
        color: #596274;
        font-family: "Courier New", monospace;
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
    }

    .panel-copy {
        color: #667085;
        font-size: 14px;
        line-height: 1.55;
        margin: 0 0 10px;
    }

    .recent-empty {
        display: flex;
        min-height: 90px;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        border-radius: 10px;
        background: #f3f1ec;
        color: #5d6675;
        text-align: center;
        font-size: 12px;
        padding: 12px;
    }

    .recent-empty strong {
        color: #353c48;
        font-size: 13px;
        margin: 5px 0 2px;
    }

    .recent-record {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding: 9px 0;
        border-bottom: 1px solid #efede8;
        color: #555f70;
        font-size: 11px;
    }

    .recent-record:last-child {
        border-bottom: 0;
    }

    .recent-category {
        border-radius: 999px;
        background: #eef3ff;
        color: #2854b8;
        padding: 4px 7px;
        font-size: 10px;
        white-space: nowrap;
    }

    .panel-footnote {
        color: #667085;
        font-size: 12px;
        margin-top: 12px;
        padding-top: 10px;
        border-top: 1px solid #efede8;
    }

    .process-step {
        min-height: 112px;
        padding: 16px 18px;
        border: 1px solid #e7e9ef;
        border-radius: 12px;
        background: #fbfcff;
        box-sizing: border-box;
    }

    .process-number {
        display: none;
    }

    .process-step > div {
        width: 100%;
    }

    .process-step h3 {
        color: #2854b8;
        font-size: 15px;
        margin: 0 0 7px;
        line-height: 1.2;
    }

    .process-step p {
        color: #4f5b70;
        font-size: 14px;
        line-height: 1.45;
        margin: 0;
    }

    .system-overview {
        color: #667085;
        font-size: 13px;
        line-height: 1.65;
    }

    .system-overview strong {
        color: #303948;
    }

    div.stButton > button {
        background: linear-gradient(100deg, #635bdb, #5145bd);
        color: white;
        border: 0;
        border-radius: 10px;
        padding: 12px 18px;
        font-size: 14px;
        font-weight: 700;
        transition: .2s ease;
    }

    div.stButton > button:hover {
        background: linear-gradient(100deg, #5145bd, #4338a8);
        color: white;
        transform: translateY(-1px);
        box-shadow: 0 7px 16px rgba(80, 69, 189, .18);
    }

    div[data-testid="stDownloadButton"] > button {
        background: linear-gradient(100deg, #635bdb, #5145bd) !important;
        color: #ffffff !important;
        border: 0 !important;
        border-radius: 10px !important;
        padding: 12px 18px !important;
        font-size: 14px !important;
        font-weight: 700 !important;
    }

    div[data-testid="stDownloadButton"] > button *,
    div[data-testid="stDownloadButton"] > button p {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    div[data-testid="stDownloadButton"] > button:hover {
        background: linear-gradient(100deg, #5145bd, #4338a8) !important;
        color: #ffffff !important;
        transform: translateY(-1px);
        box-shadow: 0 7px 16px rgba(80, 69, 189, .18);
    }

    [data-testid="stFileUploader"] {
        background: #ffffff;
        border: 1px dashed #d9d6ce;
        border-radius: 11px;
        padding: 0;
        overflow: hidden;
    }

    [data-testid="stFileUploader"] label {
        color: #35415d !important;
        display: none;
    }

    [data-testid="stFileUploader"] section {
        background: #f5f7fc !important;
        border: 1px dashed #b9bee0 !important;
        min-height: 58px;
        padding: 8px 10px;
        overflow: hidden;
    }

    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] section span,
    [data-testid="stFileUploader"] section small {
        color: #4b5672 !important;
    }

    [data-testid="stFileUploader"] section button {
        background: #635bdb !important;
        border: 0 !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        min-height: 42px !important;
        height: 42px !important;
        width: 92px !important;
        padding: 0 18px !important;
        margin: 0 !important;
        font-size: 0 !important;
        font-weight: 700 !important;
        white-space: nowrap;
        line-height: 42px !important;
    }

    [data-testid="stFileUploader"] section button * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    [data-testid="stFileUploader"] section button svg {
        display: none !important;
    }

    [data-testid="stFileUploader"] section button > div,
    [data-testid="stFileUploader"] section button > span,
    [data-testid="stFileUploader"] section button > svg {
        display: none !important;
    }

    [data-testid="stFileUploader"] section button p {
        display: none !important;
    }

    [data-testid="stFileUploader"] section button::after {
        content: "Upload";
        display: inline-block;
        color: #ffffff;
        font-family: "Times New Roman", Times, serif;
        font-size: 13px;
        font-weight: 700;
        line-height: 42px;
    }

    [data-testid="stFileUploader"] section button:hover {
        background: #5145bd !important;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }

    @media (max-width: 1100px) {
        [data-testid="stMainBlockContainer"],
        .block-container {
            max-width: 100%;
            padding-left: 24px;
            padding-right: 24px;
        }
    }

    @media (max-width: 900px) {
        div[data-testid="stHorizontalBlock"]:has(.top-brand) {
            flex-wrap: wrap;
            row-gap: 8px;
        }

        .category-grid {
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }

        div[data-testid="stHorizontalBlock"]:has(.top-brand) > div[data-testid="stColumn"]:has(.top-brand),
        div[data-testid="stHorizontalBlock"]:has(.top-brand) > div[data-testid="stColumn"]:has(.top-actions) {
            flex: 1 1 45% !important;
            min-width: 0;
        }

        div[data-testid="stHorizontalBlock"]:has(.top-brand) > div[data-testid="stColumn"]:has([data-testid="stRadio"]) {
            position: static !important;
            transform: none;
            width: 100% !important;
            max-width: none;
            order: 3;
            flex: 1 1 100% !important;
            min-width: 0;
        }

        [data-testid="stRadio"] [role="radiogroup"] {
            flex-wrap: wrap;
            width: 100%;
            border-radius: 14px;
        }

        div[data-testid="stHorizontalBlock"]:has(.dashboard-panel-anchor) {
            flex-wrap: wrap;
            row-gap: 14px;
        }

        div[data-testid="stHorizontalBlock"]:has(.dashboard-panel-anchor) > div[data-testid="stColumn"] {
            flex: 1 1 100% !important;
            min-width: 0;
        }

        div[data-testid="stHorizontalBlock"]:has(.hero) > div[data-testid="stColumn"] {
            flex: 1 1 100% !important;
            min-width: 0;
        }

        .accepted-files {
            margin-top: 0;
        }

        div[data-testid="stColumn"]:has(.dashboard-panel-anchor) {
            padding: 16px;
        }
    }

    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"],
        .block-container {
            padding-left: 16px;
            padding-right: 16px;
        }

        .category-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .hero {
            min-height: 130px;
            padding: 20px 0;
            margin-bottom: 10px;
        }

        .top-brand {
            min-height: 40px;
        }

        .top-status {
            display: block;
            margin-top: 0;
            text-align: right;
        }

        [data-testid="stRadio"] [role="radiogroup"] {
            justify-content: flex-start;
        }

        [data-testid="stRadioGroup"] > div {
            flex: 1 1 calc(50% - 6px);
            min-width: 0;
        }

        [data-testid="stRadio"] label {
            width: 100%;
            box-sizing: border-box;
            padding: 7px 5px;
            text-align: center;
        }

        div[data-testid="stHorizontalBlock"]:has(.metric-card) {
            flex-wrap: wrap;
            row-gap: 10px;
        }

        div[data-testid="stHorizontalBlock"]:has(.metric-card) > div[data-testid="stColumn"] {
            flex: 1 1 100% !important;
            min-width: 0;
        }

        div[data-testid="stHorizontalBlock"]:has(.process-step) {
            flex-wrap: wrap;
            row-gap: 6px;
        }

        div[data-testid="stHorizontalBlock"]:has(.process-step) > div[data-testid="stColumn"] {
            flex: 1 1 100% !important;
            min-width: 0;
        }

        .hero h1 {
            font-size: 23px;
        }

        .accepted-files {
            margin-top: 4px;
        }

        .app-footer {
            padding-top: 20px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# MODEL LABELS AND FILES
# ------------------------------------------------------------
LABEL_TO_CATEGORY = {
    0: "Advocate", 1: "Arts", 2: "Automation Testing",
    3: "Blockchain", 4: "Business Analyst", 5: "Civil Engineer",
    6: "Data Science", 7: "Database", 8: "DevOps Engineer",
    9: "DotNet Developer", 10: "ETL Developer",
    11: "Electrical Engineering", 12: "HR", 13: "Hadoop",
    14: "Health and Fitness", 15: "Java Developer",
    16: "Mechanical Engineer", 17: "Network Security Engineer",
    18: "Operations Manager", 19: "PMO", 20: "Python Developer",
    21: "SAP Developer", 22: "Sales", 23: "Testing",
    24: "Web Designing",
}

MODEL_PATH = Path("clf.pkl")
VECTORIZER_PATH = Path("tfidf.pkl")


@st.cache_resource
def load_model_files():
    """Load the trained classifier and TF-IDF vectorizer once."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError("clf.pkl was not found in the project folder.")
    if not VECTORIZER_PATH.exists():
        raise FileNotFoundError("tfidf.pkl was not found in the project folder.")

    with MODEL_PATH.open("rb") as model_file:
        classifier = pickle.load(model_file)
    with VECTORIZER_PATH.open("rb") as vectorizer_file:
        vectorizer = pickle.load(vectorizer_file)

    return classifier, vectorizer


# ------------------------------------------------------------
# NLP PREPROCESSING
# ------------------------------------------------------------
@st.cache_resource
def prepare_nltk():
    """Make sure the NLTK resources required by preprocessing are available."""
    resources = {
        "tokenizers/punkt": "punkt",
        "corpora/stopwords": "stopwords",
        "corpora/wordnet": "wordnet",
        "corpora/omw-1.4": "omw-1.4",
    }
    for resource_path, package_name in resources.items():
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(package_name, quiet=True)

    from nltk.stem import WordNetLemmatizer
    from nltk.corpus import stopwords

    return WordNetLemmatizer(), set(stopwords.words("english"))


def clean_resume(text):
    """Keep letters, numbers and whitespace; normalize line breaks."""
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def remove_stopwords(text, stop_words):
    words = text.split()
    return " ".join(word for word in words if word.lower() not in stop_words)


def lemmatize(text, lemmatizer):
    # Use a simple word split to avoid depending on extra tokenizer packages.
    words = text.split()
    return " ".join(lemmatizer.lemmatize(word.lower()) for word in words)


def preprocess_resume(text, lemmatizer, stop_words):
    cleaned = clean_resume(text)
    without_stopwords = remove_stopwords(cleaned, stop_words)
    return lemmatize(without_stopwords, lemmatizer)


# ------------------------------------------------------------
# RESUME FILE EXTRACTION
# ------------------------------------------------------------
def extract_resume_text(uploaded_file):
    """Extract text from TXT or PDF uploads."""
    suffix = Path(uploaded_file.name).suffix.lower()

    if suffix == ".txt":
        raw_bytes = uploaded_file.getvalue()
        try:
            return raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            return raw_bytes.decode("latin-1", errors="ignore")

    if suffix == ".pdf":
        if PdfReader is None:
            raise RuntimeError(
                "PDF support is not installed. Run: python -m pip install pypdf"
            )

        try:
            reader = PdfReader(uploaded_file)
            pages = []
            for page in reader.pages:
                pages.append(page.extract_text() or "")
            return "\n".join(pages).strip()
        except Exception as exc:
            raise RuntimeError(f"Could not read this PDF: {exc}") from exc

    raise ValueError("Unsupported file type. Upload a PDF or TXT resume.")


def predict_resume(text, classifier, vectorizer, lemmatizer, stop_words):
    processed_text = preprocess_resume(text, lemmatizer, stop_words)

    if not processed_text.strip():
        raise ValueError("No readable resume text was found in this file.")

    transformed_text = vectorizer.transform([processed_text])
    prediction = classifier.predict(transformed_text)[0]

    # Convert NumPy integer labels to regular Python integers when needed.
    try:
        prediction_key = int(prediction)
    except (TypeError, ValueError):
        prediction_key = prediction

    category = LABEL_TO_CATEGORY.get(prediction_key, str(prediction))
    return category


# ------------------------------------------------------------
# SESSION STATE
# ------------------------------------------------------------
if "screening_history" not in st.session_state:
    st.session_state.screening_history = []

if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()


# ------------------------------------------------------------
# REUSABLE UI HELPERS
# ------------------------------------------------------------
def render_hero(kicker, title, description):
    safe_title = html.escape(title)
    safe_kicker = html.escape(kicker)
    safe_description = html.escape(description)

    st.markdown(
        textwrap.dedent(
            f"""
            <section class="hero">
                <div class="hero-kicker">{safe_kicker}</div>
                <h1>{safe_title}</h1>
                <p>{safe_description}</p>
            </section>
            """
        ),
        unsafe_allow_html=True,
    )


def render_metric(label, value, note):
    st.markdown(
        textwrap.dedent(
            f"""
            <div class="metric-card">
                <div class="metric-label">{html.escape(str(label))}</div>
                <div class="metric-value">{html.escape(str(value))}</div>
                <div class="metric-note">{html.escape(str(note))}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_footer():
    st.markdown(
        textwrap.dedent(
            """
            <footer class="app-footer">
                <strong style="color:#2454d6;">ResuMatch</strong> · Smart Resume Screening System<br>
                Built with Python, Streamlit, NLP and Machine Learning<br>
                © 2026 ResuMatch · Resume classification support tool
            </footer>
            """
        ),
        unsafe_allow_html=True,
    )


def add_history(filename, category, text_length):
    record = {
        "File Name": filename,
        "Predicted Category": category,
        "Characters Read": text_length,
        "Date & Time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    }
    st.session_state.screening_history.insert(0, record)


def analyze_uploaded_files(uploaded_files, classifier, vectorizer, lemmatizer, stop_words):
    results = []
    progress = st.progress(0, text="Starting resume analysis...")

    for index, uploaded_file in enumerate(uploaded_files):
        progress.progress(
            (index + 1) / len(uploaded_files),
            text=f"Analyzing {uploaded_file.name}...",
        )

        try:
            resume_text = extract_resume_text(uploaded_file)
            if not resume_text.strip():
                raise ValueError("No text could be extracted. This may be a scanned PDF.")

            category = predict_resume(
                resume_text,
                classifier,
                vectorizer,
                lemmatizer,
                stop_words,
            )

            file_signature = f"{uploaded_file.name}:{len(uploaded_file.getvalue())}:{category}"
            if file_signature not in st.session_state.processed_files:
                add_history(uploaded_file.name, category, len(resume_text))
                st.session_state.processed_files.add(file_signature)

            results.append(
                {
                    "Resume": uploaded_file.name,
                    "Predicted Category": category,
                    "Characters Extracted": len(resume_text),
                    "Status": "Completed",
                }
            )
        except Exception as exc:
            results.append(
                {
                    "Resume": uploaded_file.name,
                    "Predicted Category": "—",
                    "Characters Extracted": 0,
                    "Status": f"Error: {exc}",
                }
            )

    progress.empty()
    return results


def navigate_to_resume_screening():
    st.session_state.selected_page = "Resume Screening"


def handle_dashboard_screening_click():
    if st.session_state.get("dashboard_resume_uploader"):
        st.session_state.dashboard_screening_requested = True
    else:
        navigate_to_resume_screening()


# ------------------------------------------------------------
# TOP NAVIGATION
# ------------------------------------------------------------
brand_column, navigation_column, status_column = st.columns([1.8, 5.2, 1.6])
with brand_column:
    st.markdown(
        textwrap.dedent(
            f"""
            <div class="top-brand">
                <img class="top-brand-logo" src="{LOGO_DATA_URI}" alt="ResuMatch logo">
                <span class="top-brand-copy">
                    <span class="top-brand-name">ResuMatch</span>
                    <span class="top-brand-caption">Smart Screening</span>
                </span>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

with navigation_column:
    selected_page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Resume Screening", "Screening History", "About Project"],
        label_visibility="collapsed",
        key="selected_page",
        horizontal=True,
    )

with status_column:
    st.markdown(
        '<div class="top-actions">'
        '<div class="top-status">● NLP + ML Ready</div>'
        '<div class="accepted-files">📁 &nbsp; Accepts PDF · TXT</div>'
        '</div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# LOAD MODEL / NLTK RESOURCES
# ------------------------------------------------------------
model_ready = False
model_error = None
classifier = None
tfidf = None
lemmatizer = None
stop_words = None

try:
    classifier, tfidf = load_model_files()
    lemmatizer, stop_words = prepare_nltk()
    model_ready = True
except Exception as exc:
    model_error = str(exc)


# ------------------------------------------------------------
# DASHBOARD
# ------------------------------------------------------------
if selected_page == "Dashboard":
    render_hero(
        "SMART RESUME SCREENING",
        "Your Resume. Your Potential. Your Next Role.",
        "Analyze resumes, spot the right job categories, and keep candidate screening simple with NLP and machine learning.",
    )

    history = st.session_state.screening_history
    total_resumes = len(history)
    unique_categories = len({item["Predicted Category"] for item in history})

    c1, c2, c3 = st.columns(3)
    with c1:
        render_metric("Resumes Analyzed", total_resumes, "Total screening records in this session")
    with c2:
        render_metric("Categories Identified", unique_categories, "Unique predicted job categories")
    with c3:
        render_metric("Classification Engine", "NLP + ML", "TF-IDF features with trained classifier")

    st.markdown('<div class="dashboard-section-space"></div>', unsafe_allow_html=True)

    if not model_ready:
        st.error(f"Model setup issue: {model_error}")
        st.info("Keep clf.pkl and tfidf.pkl in the same folder as app.py, then install the required packages.")

    upload_column, recent_column = st.columns([1.65, 1])
    with upload_column:
        st.markdown(
            """
            <div class="dashboard-panel-anchor"></div>
            <div class="panel-title">Get Started</div>
            <p class="panel-copy">Upload one or more resumes and let ResuMatch identify a suitable professional category.</p>
            """,
            unsafe_allow_html=True,
        )
        uploaded_files = st.file_uploader(
            "Drop PDF or TXT resumes here",
            type=["pdf", "txt"],
            accept_multiple_files=True,
            key="dashboard_resume_uploader",
            label_visibility="collapsed",
            help="Upload one or more candidate resumes.",
        )
        if uploaded_files:
            st.caption(f"{len(uploaded_files)} file(s) ready to screen.")
        st.button(
            "Screen Resumes  →",
            type="primary",
            use_container_width=True,
            on_click=handle_dashboard_screening_click,
        )
        if st.session_state.pop("dashboard_screening_requested", False):
            if model_ready:
                st.session_state.latest_results = analyze_uploaded_files(
                    uploaded_files,
                    classifier,
                    tfidf,
                    lemmatizer,
                    stop_words,
                )
                st.rerun()
            else:
                st.error(f"Unable to screen resumes: {model_error}")

    with recent_column:
        st.markdown(
            '<div class="dashboard-panel-anchor"></div><div class="panel-title">Recent Classifications</div><p class="panel-copy">Your latest screening results will appear here.</p>',
            unsafe_allow_html=True,
        )
        if history:
            recent_rows = "".join(
                (
                    '<div class="recent-record">'
                    f'<span>{html.escape(str(item["File Name"]))}</span>'
                    f'<span class="recent-category">{html.escape(str(item["Predicted Category"]))}</span>'
                    '</div>'
                )
                for item in history[:4]
            )
            st.markdown(f'<div>{recent_rows}</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="recent-empty"><span>▣</span><strong>Nothing screened yet</strong><span>Drop resumes or start a batch to see predictions here.</span></div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            f'<div class="panel-footnote">{len(LABEL_TO_CATEGORY)} professional categories supported · Human review recommended</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="dashboard-section-space"></div>', unsafe_allow_html=True)

    how_column, system_column = st.columns([2.35, 1])
    with how_column:
        st.markdown(
            '<div class="dashboard-panel-anchor"></div>'
            '<div class="process-header">'
            '<div class="panel-title" style="margin:0;">How it works</div>'
            '<div class="process-engine">NLP + TF-IDF + ML</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        how_1, how_2, how_3 = st.columns(3)
        with how_1:
            st.markdown(
                '<div class="process-step"><span class="process-number">01</span><div><h3>1. Extract Text</h3><p>Pull clean candidate text from uploaded PDF and TXT files.</p></div></div>',
                unsafe_allow_html=True,
            )
        with how_2:
            st.markdown(
                '<div class="process-step"><span class="process-number">02</span><div><h3>2. Score Skills</h3><p>Weight domain keywords using trained TF-IDF features.</p></div></div>',
                unsafe_allow_html=True,
            )
        with how_3:
            st.markdown(
                '<div class="process-step"><span class="process-number">03</span><div><h3>3. Predict Role</h3><p>Suggest the best-fit job category for recruiter review.</p></div></div>',
                unsafe_allow_html=True,
            )

    with system_column:
        st.markdown(
            """
            <div class="dashboard-panel-anchor"></div>
            <div class="panel-title">System Overview</div>
            <div class="system-overview">
                ResuMatch helps organize resume screening. Predictions should be reviewed by a human recruiter.
                <br><br><strong>Pipeline</strong><br>TF-IDF · Linear ML
                <br><strong>Supported files</strong><br>PDF · TXT
            </div>
            """,
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------
# RESUME SCREENING
# ------------------------------------------------------------
elif selected_page == "Resume Screening":
    render_hero(
        "CANDIDATE ANALYSIS",
        "Resume Screening",
        "Upload candidate resumes to extract their text and predict the most suitable professional category.",
    )

    if not model_ready:
        st.error(f"Unable to load the screening model: {model_error}")
        st.warning("Make sure clf.pkl and tfidf.pkl are present beside app.py and your Python dependencies are installed.")
    else:
        st.markdown('<div class="section-title">Upload Resume Files</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-subtitle">Supported formats: PDF and TXT. Scanned image-only PDFs may not contain extractable text.</div>',
            unsafe_allow_html=True,
        )

        uploaded_files = st.file_uploader(
            "Choose resume files",
            type=["pdf", "txt"],
            accept_multiple_files=True,
            help="Upload one or more candidate resumes.",
        )

        if uploaded_files:
            st.caption(f"{len(uploaded_files)} file(s) selected.")
            if st.button("Analyze Selected Resumes", type="primary", use_container_width=True):
                st.session_state.latest_results = analyze_uploaded_files(
                    uploaded_files,
                    classifier,
                    tfidf,
                    lemmatizer,
                    stop_words,
                )

        latest_results = st.session_state.get("latest_results", [])
        if latest_results:
            st.markdown('<div class="section-title">Screening Results</div>', unsafe_allow_html=True)
            success_count = sum(row["Status"] == "Completed" for row in latest_results)
            st.success(f"Analysis complete: {success_count} of {len(latest_results)} resume(s) processed successfully.")

            for row in latest_results:
                if row["Status"] == "Completed":
                    st.markdown(
                        textwrap.dedent(
                            f"""
                            <div class="result-box">
                                <div class="result-label">Predicted professional category</div>
                                <div class="result-category">{html.escape(row["Predicted Category"])}</div>
                                <div style="color:#7b72ad;font-size:13px;margin-top:8px;">
                                    Resume: {html.escape(row["Resume"])}
                                </div>
                            </div>
                            """
                        ),
                        unsafe_allow_html=True,
                    )
                else:
                    st.warning(f'{row["Resume"]}: {row["Status"]}')

            st.dataframe(latest_results, use_container_width=True, hide_index=True)

            csv_data = __import__("pandas").DataFrame(latest_results).to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Results as CSV",
                data=csv_data,
                file_name="resume_screening_results.csv",
                mime="text/csv",
                use_container_width=True,
            )

# ------------------------------------------------------------
# SCREENING HISTORY
# ------------------------------------------------------------
elif selected_page == "Screening History":
    render_hero(
        "SCREENING RECORDS",
        "Screening History",
        "Review resume classifications completed during the current application session.",
    )

    history = st.session_state.screening_history
    if history:
        st.markdown('<div class="section-title">All Screening Records</div>', unsafe_allow_html=True)
        st.dataframe(history, use_container_width=True, hide_index=True)

        import pandas as pd
        csv_data = pd.DataFrame(history).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Export History as CSV",
            data=csv_data,
            file_name="resume_screening_history.csv",
            mime="text/csv",
        )

        if st.button("Clear Screening History"):
            st.session_state.screening_history = []
            st.session_state.processed_files = set()
            st.session_state.latest_results = []
            st.rerun()
    else:
        st.markdown(
            '<div class="info-card"><h3>No screening records yet</h3><p>Once you analyze resumes, your results will appear here. History is stored in the current Streamlit session.</p></div>',
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------
# ABOUT PROJECT
# ------------------------------------------------------------
elif selected_page == "About Project":
    render_hero(
        "PROJECT INFORMATION",
        "About ResuMatch",
        "An NLP-powered resume classification and professional category identification system.",
    )

    st.markdown('<div class="section-title">Project Overview</div>', unsafe_allow_html=True)
    st.markdown(
        """
        ResuMatch is a resume screening application that processes resume text and predicts
        a professional category using a previously trained machine-learning classifier.
        It is designed to support early-stage organization of candidate profiles.
        """,
    )

    st.markdown('<div class="section-title">Technologies Used</div>', unsafe_allow_html=True)
    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown('<div class="info-card"><h3>Python + Streamlit</h3><p>Application logic and interactive web interface.</p></div>', unsafe_allow_html=True)
    with t2:
        st.markdown('<div class="info-card"><h3>NLTK + NLP</h3><p>Text cleaning, stopword removal and lemmatization.</p></div>', unsafe_allow_html=True)
    with t3:
        st.markdown('<div class="info-card"><h3>TF-IDF + ML</h3><p>Text feature extraction and resume category prediction.</p></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Supported Professional Categories</div>', unsafe_allow_html=True)
    category_boxes = "".join(
        f'<div class="category-box">{html.escape(category)}</div>'
        for category in LABEL_TO_CATEGORY.values()
    )
    st.markdown(
        f'<div class="category-grid">{category_boxes}</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">Developed by</div>', unsafe_allow_html=True)
    author_1, author_2 = st.columns(2)
    with author_1:
        st.markdown('<div class="author-card">Pranjali Srivastava</div>', unsafe_allow_html=True)
    with author_2:
        st.markdown('<div class="author-card">Simran</div>', unsafe_allow_html=True)

# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------
render_footer()
