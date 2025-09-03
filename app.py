import streamlit as st                 # Streamlit UI framework
import json                            # For structured data if needed later
import time                            # For simple timings/spinners
from pathlib import Path               # Safe path handling
from download_pdf import build_pdf     # Your PDF generation function
import re                              # For sanitizing filenames

# Use your config.py for the API key
from config import OPENAI_API_KEY as CONFIG_API_KEY

# Import your generator classes.
from generator import ArticleGenerator, QuestionGenerator

# --- Streamlit page settings ---
st.set_page_config(
    page_title="English Lesson Generator",
    page_icon="📘",
    layout="wide"
)

# --- State init ---
def init_state():
    defaults = {
        "article_content": "",
        "questions": [],
        "solutions": [],
        "pdf_bytes": None,
        "trigger_generate": False,    # set by Enter key on topic input
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# --- Sidebar controls ---
with st.sidebar:
    st.header("⚙️ Configuration")

    english_level = st.selectbox(
        "English level (CEFR)",
        options=["A1", "A2", "B1", "B2", "C1", "C2"],
        index=3  # default B2
    )

    if not CONFIG_API_KEY:
        st.error("⚠️ No API key found in config.py")

def _trigger_from_enter():
    st.session_state["trigger_generate"] = True

topic = st.text_input(
    "Enter a topic for the lesson article",
    placeholder="e.g., The history of chess",
    key="topic_input",
    on_change=_trigger_from_enter
)

@st.cache_resource(show_spinner=False)
def build_generators(level: str, api_key: str):
    """
    Create and cache generator instances so they persist across reruns.
    Returns (article_gen, question_gen, error_or_none).
    """
    try:
        article_gen = ArticleGenerator(english_level=level, open_ai_key=api_key, model_name="gpt-3.5-turbo")
        question_gen = QuestionGenerator(english_level=level, open_ai_key=api_key, model_name="gpt-3.5-turbo")
        return article_gen, question_gen, None
    except Exception as e:
        return None, None, e

article_gen, question_gen, build_err = build_generators(english_level, CONFIG_API_KEY)

if build_err:
    st.error("Initialization failed. Ensure the 'Level Description' folder with A1–C2 .txt files exists.")

# --- Single action: generate everything at once ---
generate_all_btn = st.button(
    "Generate Lesson (Article + MCQs + PDF)",
    type="primary"
)

should_generate = generate_all_btn or st.session_state.get("trigger_generate")

if should_generate:
    # consume the Enter-trigger so it doesn't re-fire on rerun
    st.session_state["trigger_generate"] = False

    # reset prior outputs
    st.session_state["article_content"] = ""
    st.session_state["questions"] = []
    st.session_state["solutions"] = []
    st.session_state["pdf_bytes"] = None

    # basic validation
    if not topic.strip():
        st.warning("Please enter a topic before generating.")
    elif not CONFIG_API_KEY:
        st.error("No API key found in config.py")
    elif build_err or not (article_gen and question_gen):
        st.error("Generators not initialized. Check your config and Level Description files.")
    else:
        # Generate article, questions, solutions, and pdf in one spinner
        with st.spinner("Generating lesson (article, questions, and PDF)..."):
            try:
                # 1) Article
                content = article_gen.generate_article(topic)
                content = f"{content}".strip()
                st.session_state["article_content"] = content

                # 2) MCQs
                _, questions = question_gen._generate_multiple_choice_questions(
                    st.session_state["article_content"],
                    number_of_questions=5
                )
                st.session_state["questions"] = questions

                # 3) Answer key (solutions)
                _, solutions = question_gen.generate_solutions(
                    st.session_state["article_content"],
                    st.session_state["questions"]
                )
                st.session_state["solutions"] = solutions

                # 4) Build PDF immediately
                pdf_bytes = build_pdf(
                    english_level=english_level,
                    topic=topic,
                    article=st.session_state["article_content"],
                    questions=st.session_state["questions"],
                    solutions=st.session_state["solutions"]
                )
                st.session_state["pdf_bytes"] = pdf_bytes

                st.success("Lesson generated successfully.")

            except Exception as e:
                st.error(f"Lesson generation failed: {e}")

# --- Display results (if present) ---
if st.session_state["article_content"]:
    st.subheader("Article")
    col_text, col_spacer2 = st.columns([3, 2])
    with col_text:
        paragraphs = st.session_state["article_content"].split("\n\n")
        for p in paragraphs:
            if p.strip():
                st.markdown(p.strip())

if st.session_state["questions"]:
    st.subheader("Questions")
    for idx, q in enumerate(st.session_state["questions"], start=1):
        st.markdown(f"**{q['question']}**")
        for opt in q["options"]:
            st.markdown(f"- {opt}")

#if st.session_state["solutions"]:
#    st.subheader("Answer Key")
#    for idx, line in enumerate(st.session_state["solutions"], start=1):
#        st.markdown(f"{idx}. {line}")

# --- Always show a download button if we have a PDF ready ---
if st.session_state.get("pdf_bytes"):
    # sanitize filename
    topic_filename = re.sub(r"[^\w\s-]", "", topic).strip().lower()
    topic_filename = re.sub(r"[-\s]+", "-", topic_filename)
    st.download_button(
        label="Download Lesson as PDF",
        data=st.session_state["pdf_bytes"],
        file_name=f"{topic_filename}_{english_level}.pdf",
        mime="application/pdf"
    )