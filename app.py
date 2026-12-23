import streamlit as st
import pickle
import nltk
import re
import html
import textwrap
from pathlib import Path
from datetime import datetime
from collections import Counter

# Optional PDF reader. Install with: python -m pip install pypdf
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="ResumeIQ | Resume Screening",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# THEME / CSS
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --primary: #635bdb;
        --primary-dark: #4338a8;
        --accent: #e34d65;
        --ink: #18243b;
        --muted: #71809b;
        --surface: #ffffff;
        --page: #f5f7fc;
        --border: #e4e9f3;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: var(--page);
        color: var(--ink);
        font-family: Inter, "Segoe UI", sans-serif;
    }

    [data-testid="stHeader"] {
        background: rgba(245, 247, 252, 0.92);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #171c35 0%, #222747 100%);
        border-right: 1px solid rgba(255,255,255,.08);
    }

    [data-testid="stSidebar"] * {
        color: #eef1ff !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 7px 10px;
        border-radius: 9px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,.08);
    }

    .brand-block {
        padding: 18px 16px 22px;
        margin-bottom: 20px;
        border-bottom: 1px solid rgba(255,255,255,.14);
    }

    .brand-logo {
        width: 44px;
        height: 44px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 13px;
        background: linear-gradient(135deg, #7569ed, #e34d65);
        font-size: 22px;
        margin-bottom: 12px;
    }

    .brand-name {
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -.6px;
        color: #fff;
    }

    .brand-caption {
        color: #aab4d5;
        font-size: 11px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-top: 4px;
    }

    .sidebar-status {
        margin-top: 28px;
        padding: 15px;
        background: rgba(255,255,255,.07);
        border: 1px solid rgba(255,255,255,.09);
        border-radius: 13px;
        font-size: 12px;
        color: #b9c4e5;
    }

    .status-dot {
        color: #5ce0a0;
        font-size: 15px;
        margin-right: 7px;
    }

    .hero {
        padding: 36px 40px;
        border-radius: 22px;
        background: linear-gradient(115deg, #282b58 0%, #6354c6 68%, #7666e8 100%);
        color: white;
        margin-bottom: 26px;
        box-shadow: 0 15px 35px rgba(70, 63, 160, .12);
    }

    .hero-kicker {
        color: #d6d2ff;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.6px;
        text-transform: uppercase;
        margin-bottom: 12px;
    }

    .hero h1 {
        color: #fff;
        font-size: 34px;
        line-height: 1.2;
        margin: 0 0 12px 0;
        letter-spacing: -.8px;
    }

    .hero p {
        color: #e7e6ff;
        font-size: 15px;
        margin: 0;
        max-width: 780px;
        line-height: 1.7;
    }

    .metric-card {
        background: white;
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 22px 24px;
        min-height: 142px;
        box-shadow: 0 5px 18px rgba(29, 45, 84, .035);
    }

    .metric-label {
        color: #7b86a1;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .metric-value {
        color: #202b49;
        font-size: 32px;
        font-weight: 800;
        margin-top: 12px;
        line-height: 1.2;
    }

    .metric-note {
        color: #8a95ac;
        font-size: 12px;
        margin-top: 10px;
    }

    .section-title {
        color: #202b49;
        font-size: 22px;
        font-weight: 800;
        margin: 25px 0 7px;
    }

    .section-subtitle {
        color: #7b86a1;
        font-size: 14px;
        margin-bottom: 18px;
    }

    .info-card {
        background: white;
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 22px;
        box-shadow: 0 5px 18px rgba(29, 45, 84, .035);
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

    .category-chip {
        display: inline-block;
        padding: 8px 12px;
        margin: 5px 6px 5px 0;
        border: 1px solid #e2e5f6;
        border-radius: 999px;
        background: #f0f1ff;
        color: #5147b6;
        font-size: 12px;
        font-weight: 700;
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
        color: #8792aa;
        font-size: 12px;
        padding: 30px 10px 15px;
        line-height: 1.8;
    }

    div.stButton > button {
        background: linear-gradient(100deg, #635bdb, #5145bd);
        color: white;
        border: 0;
        border-radius: 10px;
        padding: 10px 18px;
        font-weight: 700;
        transition: .2s ease;
    }

    div.stButton > button:hover {
        background: linear-gradient(100deg, #5145bd, #4338a8);
        color: white;
        transform: translateY(-1px);
        box-shadow: 0 7px 16px rgba(80, 69, 189, .18);
    }

    [data-testid="stFileUploader"] {
        background: white;
        border: 1px dashed #b9bee0;
        border-radius: 15px;
        padding: 12px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }

    @media (max-width: 800px) {
        .hero { padding: 28px 24px; }
        .hero h1 { font-size: 27px; }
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
                <strong style="color:#635bdb;">ResumeIQ</strong> · Smart Resume Screening System<br>
                Built with Python, Streamlit, NLP and Machine Learning<br>
                © 2026 ResumeIQ · Resume classification support tool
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


# ------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------
with st.sidebar:
    st.markdown(
        textwrap.dedent(
            """
            <div class="brand-block">
                <div class="brand-logo">📄</div>
                <div class="brand-name">ResumeIQ</div>
                <div class="brand-caption">Smart Resume Screening</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    selected_page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Resume Screening", "Screening History", "About Project"],
        label_visibility="collapsed",
    )

    st.markdown(
        textwrap.dedent(
            """
            <div class="sidebar-status">
                <span class="status-dot">●</span><strong>System Overview</strong><br><br>
                Classification engine<br>
                <b>NLP + TF-IDF + ML</b><br><br>
                Supported files<br>
                <b>PDF · TXT</b><br><br>
                ResumeIQ helps organize resume screening. Predictions should be reviewed
                by a human recruiter.
            </div>
            """
        ),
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
        "SMART RESUME SCREENING · RESUMEIQ",
        "Resume Screening Dashboard",
        "Analyze resumes, identify professional categories, and simplify candidate screening with NLP and machine learning.",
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

    st.markdown('<div class="section-title">Get Started</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Upload one or multiple resumes and let ResumeIQ predict a professional category for each candidate.</div>',
        unsafe_allow_html=True,
    )

    if not model_ready:
        st.error(f"Model setup issue: {model_error}")
        st.info("Keep clf.pkl and tfidf.pkl in the same folder as app.py, then install the required packages.")

    if st.button("Start Resume Screening  →", use_container_width=True):
        st.session_state.page_from_dashboard = "Resume Screening"
        st.rerun()

    st.markdown('<div class="section-title">How it works</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            '<div class="info-card"><h3>01 · Upload resumes</h3><p>Select PDF or TXT resume files. You can upload multiple resumes in one batch.</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            '<div class="info-card"><h3>02 · NLP processing</h3><p>Resume text is cleaned, stopwords are removed, and words are lemmatized before TF-IDF conversion.</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            '<div class="info-card"><h3>03 · Category prediction</h3><p>The trained classifier predicts the closest available professional category for each resume.</p></div>',
            unsafe_allow_html=True,
        )

    if history:
        st.markdown('<div class="section-title">Recent Screening Activity</div>', unsafe_allow_html=True)
        st.dataframe(history[:5], use_container_width=True, hide_index=True)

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
                            tfidf,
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
                st.session_state.latest_results = results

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
        "About ResumeIQ",
        "An NLP-powered resume classification and professional category identification system.",
    )

    st.markdown('<div class="section-title">Project Overview</div>', unsafe_allow_html=True)
    st.markdown(
        """
        ResumeIQ is a resume screening application that processes resume text and predicts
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
    chips = "".join(
        f'<span class="category-chip">{html.escape(category)}</span>'
        for category in LABEL_TO_CATEGORY.values()
    )
    st.markdown(f'<div>{chips}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">Important Note</div>', unsafe_allow_html=True)
    st.warning(
        "ResumeIQ is a decision-support tool, not a hiring decision-maker. "
        "Predictions may be incorrect or biased; recruiters should review resumes manually "
        "and never reject a candidate solely because of an automated category prediction."
    )

# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------
render_footer()
