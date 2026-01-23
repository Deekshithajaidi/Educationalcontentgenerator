import streamlit as st
from openai import OpenAI
import tempfile, os

from utils.youtube_audio import download_audio
from utils.video_audio import extract_audio_from_video
from utils.transcriber import transcribe_audio
from utils.pdf_reader import extract_text_from_pdf
from utils.web_reader import extract_text_from_website
from utils.text_to_audio import generate_audio_from_text

from pdf2image import convert_from_bytes
import pytesseract


# ---------------- APP CONFIG ----------------
st.set_page_config(page_title="AI Study Assistant", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600&display=swap');

/* ===== SOFT CREAM BACKGROUND ===== */
html, body {
    background-color: #FFFDF5 !important;
}

/* Streamlit main container */
.stApp {
    background-color: #FFFDF5 !important;
}

/* Content card */
section.main > div {
    background-color: #FFF8E6;
    border-radius: 16px;
    padding: 2.5rem;
}

/* ===== GLOBAL FONT (CLEAN TYPEWRITER) ===== */
html, body, div, span, applet, object, iframe,
h1, h2, h3, h4, h5, h6, p, blockquote, pre,
a, abbr, acronym, address, big, cite, code,
del, dfn, em, img, ins, kbd, q, s, samp,
small, strike, strong, sub, sup, tt, var,
b, u, i, center,
dl, dt, dd, ol, ul, li,
fieldset, form, label, legend,
table, caption, tbody, tfoot, thead, tr, th, td,
article, aside, canvas, details, embed,
figure, figcaption, footer, header, hgroup,
menu, nav, output, ruby, section, summary,
time, mark, audio, video,
input, textarea, select, button,
.stButton, .stRadio, .stCheckbox, .stSelectbox,
[class*="css"] {
    font-family: 'IBM Plex Mono', monospace !important;
    color: #2E2E2E;
}

/* ===== BUTTONS (BRIGHT BUT SOFT YELLOW) ===== */
.stButton > button {
    background-color: #FFE08A;
    color: #2E2E2E;
    border-radius: 10px;
    border: none;
    padding: 0.5rem 1.2rem;
}

/* ===== RADIO OPTIONS ===== */
.stRadio label {
    background-color: #FFF2C6;
    padding: 10px 14px;
    border-radius: 10px;
    margin: 6px 0;
}
</style>
""", unsafe_allow_html=True)

client = OpenAI()

if "step" not in st.session_state:
    st.session_state.step = 1


# ---------------- HELPERS ----------------
def back_button(prev_step):
    if st.button("Back"):
        st.session_state.step = prev_step
        st.rerun()


def save_uploaded_file(uploaded_file):
    suffix = os.path.splitext(uploaded_file.name)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        return tmp.name


def extract_text_from_scanned_pdf(uploaded_file):
    images = convert_from_bytes(uploaded_file.read())
    return "".join(pytesseract.image_to_string(img) for img in images)


# ---------------- LLM FUNCTIONS ----------------
def generate_structured_notes_llm(text, level):
    prompt = f"""
Create structured study notes.

LEARNER LEVEL: {level}

1. Definition
2. Explanation
3. Key Points

RULES:
- Use ONLY information present in the text
- Do NOT add external knowledge

TEXT:
{text}
"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    ).choices[0].message.content


def generate_external_explanation_llm(text, level):
    prompt = f"""
Explain the topic in more depth.

LEARNER LEVEL: {level}

CONTENT:
{text}
"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    ).choices[0].message.content


def generate_quiz_llm(text):
    prompt = f"""
Create EXACTLY 2 multiple-choice questions (MCQs) based ONLY on the text below.

RULES:
- 4 options (A, B, C, D)
- EXACTLY ONE correct answer
- FOLLOW THE FORMAT STRICTLY

FORMAT (DO NOT CHANGE):

Q1. <question>
A. <option>
B. <option>
C. <option>
D. <option>
Answer: <A/B/C/D>

Q2. <question>
A. <option>
B. <option>
C. <option>
D. <option>
Answer: <A/B/C/D>

TEXT:
{text}
"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    ).choices[0].message.content


def generate_flashcards_llm(text, level):
    prompt = f"""
Create flashcards.

LEARNER LEVEL: {level}

FORMAT:
Q: <question>
A: <answer>

TEXT:
{text}
"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    ).choices[0].message.content


# ---------------- PARSERS ----------------
def parse_quiz(text):
    quiz = []
    for block in text.strip().split("\n\n"):
        lines = block.split("\n")
        opts = [l for l in lines if l.startswith(("A.", "B.", "C.", "D."))]
        ans = [l for l in lines if l.lower().startswith("answer")]
        if opts and ans:
            quiz.append({
                "q": lines[0],
                "opts": opts,
                "ans": ans[0].split(":")[-1].strip()
            })
    return quiz


def parse_flashcards(text):
    cards = []

    for block in text.strip().split("\n\n"):
        question = None
        answer = None

        for line in block.split("\n"):
            line = line.strip()
            if line.startswith("Q:"):
                question = line.replace("Q:", "").strip()
            elif line.startswith("A:"):
                answer = line.replace("A:", "").strip()

        if question and answer:
            cards.append({
                "q": question,
                "a": answer
            })

    return cards



def explain_again():
    return "Some answers were incorrect. Please review the explanation above and revise."


# ================= FLOW =================

# PAGE 1 — LEVEL
if st.session_state.step == 1:
    st.markdown("## Educational Content Generator")
    st.markdown("*An intelligent workspace for structured learning.*")
    st.markdown("---")

    st.title("Choose Learner Level")
    st.session_state.level = st.radio(
        "Select level:", ["Beginner", "Intermediate", "Advanced"]
    )
    if st.button("Next"):
        st.session_state.step = 2
        st.rerun()


# PAGE 2 — NAVIGATION
elif st.session_state.step == 2:
    st.title("Input Source")
    back_button(1)
    if st.button("Continue"):
        st.session_state.step = 3
        st.rerun()


# PAGE 3 — INPUT
elif st.session_state.step == 3:
    st.title("Provide Input")
    back_button(2)

    choice = st.radio(
        "Choose input type:",
        ["YouTube URL", "Website URL", "Video File", "Audio File", "PDF Document"]
    )

    if choice in ["YouTube URL", "Website URL"]:
        url = st.text_input("Enter URL")
    else:
        file = st.file_uploader(
            "Upload file",
            type=["mp4", "mp3", "wav", "pdf"]
        )

    if st.button("Process Input"):
        if choice == "YouTube URL":
            audio_path = download_audio(url)
            text = transcribe_audio(audio_path)

        elif choice == "Website URL":
            text = extract_text_from_website(url)

        elif choice == "Video File":
            video_path = save_uploaded_file(file)
            audio_path = extract_audio_from_video(video_path)
            text = transcribe_audio(audio_path)

        elif choice == "Audio File":
            audio_path = save_uploaded_file(file)
            text = transcribe_audio(audio_path)

        else:
            pdf_path = save_uploaded_file(file)
            text = extract_text_from_pdf(pdf_path)
            if not text.strip():
                text = extract_text_from_scanned_pdf(file)

        st.session_state.text = text
        st.session_state.step = 4
        st.rerun()


# PAGE 4 — NOTES
elif st.session_state.step == 4:
    st.title("Structured Study Notes")
    back_button(3)

    st.session_state.notes = generate_structured_notes_llm(
        st.session_state.text,
        st.session_state.level
    )
    st.write(st.session_state.notes)

    if st.button("Continue"):
        st.session_state.step = 5
        st.rerun()


# PAGE 5 — EXPLANATION
elif st.session_state.step == 5:
    st.title("Do you want an extended explanation?")
    back_button(4)

    if st.button("Yes"):
        st.session_state.expanded = generate_external_explanation_llm(
            st.session_state.text,
            st.session_state.level
        )
        st.write(st.session_state.expanded)

    if st.button("Next"):
        st.session_state.step = 6
        st.rerun()


# PAGE 6 — AUDIO
elif st.session_state.step == 6:
    st.title("Do you want an audio explanation?")
    back_button(5)

    if st.button("Yes"):
        audio = generate_audio_from_text(
            st.session_state.get("expanded", st.session_state.notes)
        )
        st.audio(audio)

    if st.button("Next"):
        st.session_state.step = 7
        st.rerun()


# PAGE 7 — QUIZ
elif st.session_state.step == 7:
    st.title("Quiz")
    back_button(6)

    if "quiz" not in st.session_state:
        st.session_state.quiz = parse_quiz(
            generate_quiz_llm(st.session_state.text)
        )

    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    wrong = 0

    for i, q in enumerate(st.session_state.quiz):
        st.subheader(q["q"])
        option_map = {opt[0]: opt for opt in q["opts"]}

        ans = st.radio(
            "Choose an answer:",
            list(option_map.keys()),
            format_func=lambda x: option_map[x],
            key=f"quiz_{i}"
        )

        if ans != q["ans"]:
            wrong += 1

    if st.button("Submit Quiz"):
        st.session_state.quiz_wrong = wrong
        st.session_state.quiz_submitted = True

    if st.session_state.quiz_submitted:
        if st.session_state.quiz_wrong:
            st.error(explain_again())
        else:
            st.success("Excellent understanding!")

        if st.button("Continue"):
            del st.session_state.quiz
            del st.session_state.quiz_submitted
            del st.session_state.quiz_wrong
            st.session_state.step = 8
            st.rerun()


# PAGE 8 — FLASHCARD DECISION
elif st.session_state.step == 8:
    st.title("Do you want flashcards for revision?")
    back_button(7)

    if st.button("Yes"):
        st.session_state.cards = parse_flashcards(
            generate_flashcards_llm(
                st.session_state.text,
                st.session_state.level
            )
        )
        st.session_state.card_idx = 0
        st.session_state.step = 9
        st.rerun()

    if st.button("No"):
        st.session_state.step = 10
        st.rerun()


# PAGE 9 — FLASHCARDS
elif st.session_state.step == 9:
    back_button(8)

    cards = st.session_state.cards
    i = st.session_state.card_idx

    st.title(f"Flashcard {i+1} / {len(cards)}")
    st.write(f"**Q:** {cards[i]['q']}")

    if st.button("Flip"):
        st.write(f"**A:** {cards[i]['a']}")

    if i + 1 < len(cards):
        if st.button("Next Card"):
            st.session_state.card_idx += 1
            st.rerun()
    else:
        st.success("All flashcards completed 🎉")
        if st.button("Finish Session"):
            st.session_state.step = 10
            st.rerun()


# PAGE 10 — COMPLETION
elif st.session_state.step == 10:
    st.title("Learning Session Completed")
    st.success("Great job! You’ve completed the entire learning flow.")

