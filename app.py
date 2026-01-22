import streamlit as st

from utils.youtube_audio import download_audio
from utils.video_audio import extract_audio_from_video
from utils.transcriber import transcribe_audio
from utils.pdf_reader import extract_text_from_pdf
from utils.web_reader import extract_text_from_website
from utils.text_to_audio import generate_audio_from_text

from main import (
    generate_structured_notes_llm,
    generate_external_explanation_llm,
    generate_quiz_llm,
    generate_flashcards_llm,
    parse_quiz,
    parse_flashcards,
    explain_again
)

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Educational Content Generator",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS (PASTEL + STRICT FONT + SAFE BUTTONS)
# --------------------------------------------------

def load_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600&display=swap');

    html, body, div, span, p, label, input, textarea, button,
    h1, h2, h3, h4, h5, h6 {
        font-family: 'IBM Plex Mono', monospace !important;
        color: #2E2E2E;
        background-color: #FFFDF6;
    }

    .main-title {
        font-size: 3rem;
        font-weight: 600;
        margin-bottom: 0.3em;
    }

    .subtitle {
        font-size: 1.1rem;
        color: #555555;
        margin-bottom: 2.2em;
    }

    .section-title {
        background-color: #FFF4CC;
        padding: 1em 1.2em;
        border-radius: 14px;
        margin-bottom: 1.5em;
        font-weight: 500;
        font-size: 1.6rem;
    }

    /* Primary buttons */
    .stButton > button {
        background-color: #F4D35E;
        color: #2E2E2E;
        border-radius: 10px;
        font-weight: 500;
        border: none;
    }

    /* Remove white inner layer inside buttons */
    .stButton > button span {
        background-color: transparent !important;
    }

    /* Secondary buttons (Back) */
    .stButton > button[data-testid="baseButton-secondary"] {
        background-color: transparent;
        color: #2E2E2E;
        border: 1.5px solid #F4D35E;
    }

    .stFileUploader {
        background-color: #FFFBEA;
        border-radius: 12px;
        padding: 1em;
    }

    .flip-card {
        width: 100%;
        height: 180px;
        perspective: 1000px;
        margin-bottom: 1.2em;
    }

    .flip-card-inner {
        width: 100%;
        height: 100%;
        transition: transform 0.6s;
        transform-style: preserve-3d;
    }

    .flip-card:hover .flip-card-inner {
        transform: rotateY(180deg);
    }

    .flip-card-front, .flip-card-back {
        position: absolute;
        width: 100%;
        height: 100%;
        backface-visibility: hidden;
        border-radius: 14px;
        padding: 1.2em;
        box-shadow: 0 4px 10px rgba(0,0,0,0.08);
    }

    .flip-card-front {
        background-color: #FFF4CC;
    }

    .flip-card-back {
        background-color: #FDE68A;
        transform: rotateY(180deg);
    }
    </style>
    """, unsafe_allow_html=True)


def render_global_header():
    st.markdown("""
        <div style="margin-top: 3rem; margin-bottom: 2.5rem;">
            <div class="main-title">Educational Content Generator</div>
            <div class="subtitle">
                An intelligent workspace for structured learning.
            </div>
            <hr style="
                margin-top: 2rem;
                border: none;
                border-top: 1px solid #E5E5E5;
            ">
        </div>
    """, unsafe_allow_html=True)


# APPLY STYLES AND HEADER
load_custom_css()
render_global_header()

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = 1

def next_page():
    st.session_state.page += 1

def prev_page():
    st.session_state.page -= 1

# --------------------------------------------------
# PAGE 1 — LEARNER LEVEL
# --------------------------------------------------

if st.session_state.page == 1:
    st.markdown("<div class='section-title'>Choose Learner Level</div>", unsafe_allow_html=True)

    st.session_state.learner_level = st.radio(
        "Select your level:",
        ["Beginner", "Intermediate", "Advanced"]
    )

    st.button("Next", on_click=next_page)

# --------------------------------------------------
# PAGE 2 — INPUT
# --------------------------------------------------

elif st.session_state.page == 2:
    st.markdown("<div class='section-title'>Learning Input</div>", unsafe_allow_html=True)

    st.session_state.input_type = st.selectbox(
        "Choose content source:",
        [
            "YouTube Video (URL)",
            "Website URL",
            "Local Video File",
            "PDF Document (Scanned Supported)",
            "Audio File"
        ]
    )

    uploaded_file = None
    input_url = None

    if "URL" in st.session_state.input_type:
        input_url = st.text_input("Paste URL here")
    else:
        uploaded_file = st.file_uploader(
            "Upload file",
            type=["mp4", "mp3", "wav", "pdf"]
        )

    col1, col2 = st.columns(2)
    with col1:
        st.button("Back", on_click=prev_page, type="secondary")

    with col2:
        if st.button("Generate"):
            with st.spinner("Processing input..."):
                if st.session_state.input_type == "YouTube Video (URL)":
                    audio = download_audio(input_url)
                    st.session_state.text = transcribe_audio(audio)

                elif st.session_state.input_type == "Website URL":
                    st.session_state.text = extract_text_from_website(input_url)

                elif st.session_state.input_type == "Local Video File":
                    audio = extract_audio_from_video(uploaded_file)
                    st.session_state.text = transcribe_audio(audio)

                elif st.session_state.input_type == "PDF Document (Scanned Supported)":
                    st.session_state.text = extract_text_from_pdf(uploaded_file)

                elif st.session_state.input_type == "Audio File":
                    st.session_state.text = transcribe_audio(uploaded_file)

                next_page()

# --------------------------------------------------
# PAGE 3 — STRUCTURED NOTES
# --------------------------------------------------

elif st.session_state.page == 3:
    st.markdown("<div class='section-title'>Structured Notes</div>", unsafe_allow_html=True)

    if "structured_notes" not in st.session_state:
        st.session_state.structured_notes = generate_structured_notes_llm(
            st.session_state.text,
            st.session_state.learner_level
        )

    st.markdown(st.session_state.structured_notes)
    st.button("Next", on_click=next_page)

# --------------------------------------------------
# PAGE 4 — EXPANDED EXPLANATION
# --------------------------------------------------

elif st.session_state.page == 4:
    st.markdown("<div class='section-title'>Need a Deeper Explanation?</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Yes"):
            st.session_state.expanded = generate_external_explanation_llm(
                st.session_state.text,
                st.session_state.learner_level
            )
            st.markdown(st.session_state.expanded)
            st.button("Next", on_click=next_page)

    with col2:
        if st.button("No"):
            next_page()

# --------------------------------------------------
# PAGE 5 — AUDIO
# --------------------------------------------------

elif st.session_state.page == 5:
    st.markdown("<div class='section-title'>Audio Explanation</div>", unsafe_allow_html=True)

    source = st.session_state.get("expanded", st.session_state.structured_notes)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Yes"):
            audio = generate_audio_from_text(source)
            st.audio(audio)
            st.button("Next", on_click=next_page)

    with col2:
        if st.button("No"):
            next_page()

# --------------------------------------------------
# PAGE 6 — QUIZ
# --------------------------------------------------

elif st.session_state.page == 6:
    st.markdown("<div class='section-title'>Knowledge Check</div>", unsafe_allow_html=True)

    quiz = parse_quiz(generate_quiz_llm(st.session_state.text))
    wrong = 0

    for i, q in enumerate(quiz):
        st.markdown(f"**{q['question']}**")
        ans = st.radio("Choose:", q["options"], key=i)
        if not ans.startswith(q["answer"]):
            wrong += 1

    if st.button("Submit"):
        if wrong:
            st.error(explain_again())
        else:
            st.success("Excellent understanding")
        st.button("Next", on_click=next_page)

# --------------------------------------------------
# PAGE 7 — FLASHCARDS
# --------------------------------------------------

elif st.session_state.page == 7:
    st.markdown("<div class='section-title'>Flashcards for Revision</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Yes"):
            cards = parse_flashcards(
                generate_flashcards_llm(
                    st.session_state.text,
                    st.session_state.learner_level
                )
            )

            for c in cards:
                st.markdown(f"""
                <div class="flip-card">
                    <div class="flip-card-inner">
                        <div class="flip-card-front">
                            <strong>Question</strong>
                            <p>{c['question']}</p>
                        </div>
                        <div class="flip-card-back">
                            <strong>Answer</strong>
                            <p>{c['answer']}</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    with col2:
        if st.button("No"):
            st.success("Learning session completed")
