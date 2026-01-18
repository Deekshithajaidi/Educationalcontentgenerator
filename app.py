import streamlit as st
from streamlit_extras.stylable_container import stylable_container
import re
import tempfile
import os

# ---------------- BACKEND IMPORTS ----------------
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
    parse_quiz,
    explain_again
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Educational Content Generator", layout="wide")

# ---------------- TYPEWRITER + PASTEL CSS ----------------
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Special+Elite&display=swap" rel="stylesheet">

<style>
html, body, [class*="css"] {
    font-family: 'Special Elite', monospace;
    background-color: #FFF7FB;
}

h1 {
    text-align: center;
    color: #4A4E69;
    font-size: 42px;
    margin-bottom: 25px;
}

h2 {
    color: #6D597A;
    font-size: 24px;
    margin-top: 30px;
    margin-bottom: 10px;
}

p, li {
    font-size: 16px;
    line-height: 1.6;
}

.card {
    background: #FFFFFF;
    border-radius: 22px;
    padding: 30px;
    margin-bottom: 30px;
    box-shadow: 0px 10px 25px rgba(0,0,0,0.06);
}

.stButton>button {
    background-color: #F2B5D4;
    color: #3A0F41;
    border-radius: 14px;
    padding: 0.6em 1.5em;
    border: none;
    font-size: 16px;
}

.stButton>button:hover {
    background-color: #E8A1C3;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
for key in ["text", "notes", "explanation", "quiz"]:
    if key not in st.session_state:
        st.session_state[key] = None

# ---------------- HELPERS ----------------
def clean_headings(text):
    text = re.sub(r"\n\d+\.\s*", "\n", text)
    text = re.sub(r"^\d+\.\s*", "", text)
    text = text.replace("Structured Study Notes", "")
    return text

def save_uploaded_file(uploaded_file):
    suffix = os.path.splitext(uploaded_file.name)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        return tmp.name

# ---------------- HEADER ----------------
st.markdown("<h1>Educational Content Generator</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align:center;'>"
    "Generate structured learning material from videos, documents, audio, and web resources"
    "</p>",
    unsafe_allow_html=True
)

# ======================================================
# INPUT SELECTION
# ======================================================
with stylable_container("input_card", css_styles=".card"):
    st.header("Select Learning Material")

    input_type = st.radio(
        "Choose input source:",
        ["YouTube", "Video", "PDF", "Website", "Audio"],
        horizontal=True
    )

    uploaded_file = None
    url = None

    if input_type in ["Video", "PDF", "Audio"]:
        uploaded_file = st.file_uploader("Upload file")

    if input_type in ["YouTube", "Website"]:
        url = st.text_input("Enter link")

    if st.button("Generate Notes"):
        with st.spinner("Processing content..."):

            # reset state for new input
            st.session_state.text = None
            st.session_state.notes = None
            st.session_state.explanation = None
            st.session_state.quiz = None

            # SINGLE CANONICAL TRANSCRIPT FILE
            transcript_path = "transcripts/generated_transcript.txt"

            if input_type == "YouTube":
                audio_path = download_audio(url)
                st.session_state.text = transcribe_audio(
                    audio_path,
                    save_path=transcript_path
                )

            elif input_type == "Video":
                video_path = save_uploaded_file(uploaded_file)
                audio_path = extract_audio_from_video(video_path)
                st.session_state.text = transcribe_audio(
                    audio_path,
                    save_path=transcript_path
                )

            elif input_type == "PDF":
                st.session_state.text = extract_text_from_pdf(uploaded_file)

            elif input_type == "Website":
                st.session_state.text = extract_text_from_website(url)

            elif input_type == "Audio":
                audio_path = save_uploaded_file(uploaded_file)
                st.session_state.text = transcribe_audio(
                    audio_path,
                    save_path=transcript_path
                )

            st.session_state.notes = generate_structured_notes_llm(
                st.session_state.text
            )

# ======================================================
# NOTES DISPLAY (NO HEADING, NO NUMBERS)
# ======================================================
if st.session_state.notes:
    with stylable_container("notes_card", css_styles=".card"):
        st.markdown(
            clean_headings(st.session_state.notes),
            unsafe_allow_html=True
        )

# ======================================================
# ADDITIONAL EXPLANATION (TYPED YES / NO)
# ======================================================
if st.session_state.notes:
    with stylable_container("explain_card", css_styles=".card"):
        st.header("Would you like a deeper explanation of this content?")

        explain_input = st.text_input(
            "Type yes or no",
            placeholder="yes / no",
            key="explain_input"
        )

        if explain_input.strip().lower() == "yes":
            if st.button("Generate Explanation"):
                with st.spinner("Generating explanation..."):
                    st.session_state.explanation = (
                        generate_external_explanation_llm(
                            st.session_state.text
                        )
                    )

if st.session_state.explanation:
    with stylable_container("expanded_card", css_styles=".card"):
        st.markdown(st.session_state.explanation, unsafe_allow_html=True)

# ======================================================
# AUDIO EXPLANATION (TYPED YES / NO)
# ======================================================
if st.session_state.notes:
    with stylable_container("audio_card", css_styles=".card"):
        st.header("Would you like an audio explanation of this content?")

        audio_input = st.text_input(
            "Type yes or no",
            placeholder="yes / no",
            key="audio_input"
        )

        if audio_input.strip().lower() == "yes":
            audio_text = (
                st.session_state.explanation
                if st.session_state.explanation
                else st.session_state.notes
            )

            with st.spinner("Generating audio explanation..."):
                audio_file = generate_audio_from_text(audio_text)

            if audio_file:
                st.audio(audio_file)
            else:
                st.warning(
                    "Audio explanation is currently unavailable due to API limitations."
                )

# ======================================================
# QUIZ
# ======================================================
if st.session_state.notes:
    with stylable_container("quiz_card", css_styles=".card"):
        st.header("Knowledge Check")

        if st.button("Generate Quiz"):
            quiz_text = generate_quiz_llm(st.session_state.notes)
            st.session_state.quiz = parse_quiz(quiz_text)

if st.session_state.quiz:
    wrong = 0

    for i, q in enumerate(st.session_state.quiz):
        st.subheader(q["question"])
        ans = st.radio("Select answer", q["options"], key=f"quiz_{i}")
        if ans and ans[0] != q["answer"]:
            wrong += 1

    if st.button("Submit Quiz"):
        if wrong > 0:
            st.warning(explain_again())
        else:
            st.success("Excellent understanding.")
