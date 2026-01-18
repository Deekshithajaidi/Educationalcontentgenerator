from utils.youtube_audio import download_audio
from utils.video_audio import extract_audio_from_video
from utils.transcriber import transcribe_audio
from utils.pdf_reader import extract_text_from_pdf
from utils.web_reader import extract_text_from_website
from utils.text_to_audio import generate_audio_from_text
from openai import OpenAI


# ---------------- LLM SETUP ----------------

client = OpenAI()


# ---------------- STRUCTURED NOTES ----------------

def generate_structured_notes_llm(text):
    prompt = f"""
You are given educational text.

TASK:
Create structured study notes with:
1. Definition
2. Explanation
3. Key Points

RULES:
- Use ONLY information present in the text
- Do NOT add external knowledge
- Do NOT invent facts
- Ignore narration, jokes, or filler
- Write in clear, student-friendly language

TEXT:
{text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an educational content generator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# ---------------- EXTERNAL EXPLANATION ----------------

def generate_external_explanation_llm(text):
    prompt = f"""
A student has studied the following content and has explicitly requested
additional explanation beyond the provided material.

TASK:
- Explain the topic in more depth
- You MAY use general background knowledge
- Keep it educational and accurate
- Explain concepts step by step

STUDIED CONTENT:
{text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are an educational tutor providing additional explanation."
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# ---------------- QUIZ GENERATION ----------------

def generate_quiz_llm(text):
    prompt = f"""
Create 2 multiple-choice questions (MCQs) based ONLY on the text below.

RULES:
- Test conceptual understanding
- 4 options (A, B, C, D)
- EXACTLY ONE correct answer
- Do NOT add external knowledge

FORMAT EXACTLY LIKE THIS:

Q1. <question>
A. <option>
B. <option>
C. <option>
D. <option>
Answer: <correct letter>

Q2. <question>
A. <option>
B. <option>
C. <option>
D. <option>
Answer: <correct letter>

TEXT:
{text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an educational quiz generator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# ---------------- QUIZ PARSING ----------------

def parse_quiz(quiz_text):
    blocks = quiz_text.strip().split("\n\n")
    quiz = []

    for block in blocks:
        lines = block.split("\n")
        quiz.append({
            "question": lines[0],
            "options": lines[1:5],
            "answer": lines[5].split(":")[1].strip()
        })

    return quiz


def explain_again():
    return (
        "Some answers were incorrect. Please review the explanation above, "
        "focusing on the definitions and reasoning presented."
    )


# ---------------- MAIN EXECUTION ----------------

if __name__ == "__main__":

    print("\nChoose input type:")
    print("1. YouTube Video (link)")
    print("2. Local Video File (MP4)")
    print("3. PDF Document")
    print("4. Website URL")
    print("5. Audio File")

    choice = input("Enter choice (1/2/3/4/5): ")

    # -------- INPUT HANDLING --------

    if choice == "1":
        youtube_url = input("Enter YouTube URL: ")

        print("\nDownloading audio...")
        audio_path = download_audio(youtube_url)

        print("Transcribing audio...")
        text = transcribe_audio(
            audio_path,
            save_path="transcripts/generated_transcript.txt"
        )

    elif choice == "2":
        video_path = input("Enter video file path: ")

        print("\nExtracting audio from video...")
        audio_path = extract_audio_from_video(video_path)

        print("Transcribing video audio...")
        text = transcribe_audio(
            audio_path,
            save_path="transcripts/generated_transcript.txt"
        )

    elif choice == "3":
        pdf_path = input("Enter PDF file path: ")

        print("\nExtracting text from PDF...")
        text = extract_text_from_pdf(pdf_path)

    elif choice == "4":
        website_url = input("Enter website URL: ")

        print("\nExtracting text from website...")
        text = extract_text_from_website(website_url)

    elif choice == "5":
        audio_path = input("Enter audio file path: ")

        print("\nTranscribing audio...")
        text = transcribe_audio(
            audio_path,
            save_path="transcripts/generated_transcript.txt"
        )

    else:
        print("Invalid choice.")
        exit()

    # -------- STRUCTURED NOTES --------

    print("\n--- STRUCTURED STUDY NOTES ---")
    structured_notes = generate_structured_notes_llm(text)
    print(structured_notes)

    # -------- OPTIONAL EXTERNAL EXPLANATION --------

    expanded_explanation = None

    more = input(
        "\nDo you want an expanded explanation using external sources? (y/n): "
    ).lower()

    if more == "y":
        print("\n--- EXPANDED EXPLANATION ---")
        expanded_explanation = generate_external_explanation_llm(text)
        print(expanded_explanation)

    # -------- OPTIONAL AUDIO GENERATION (SAFE) --------

    audio_choice = input(
        "\nDo you want a spoken audio explanation? (y/n): "
    ).lower()

    if audio_choice == "y":
        print("\nGenerating audio explanation...")

        audio_text = expanded_explanation if expanded_explanation else structured_notes
        audio_file = generate_audio_from_text(
            audio_text,
            filename="study_explanation.mp3"
        )

        if audio_file:
            print(f"Audio saved at: {audio_file}")
        else:
            print("Audio could not be generated at this time due to API limits.")

    # -------- QUIZ --------

    print("\n--- QUIZ ---")
    quiz_text = generate_quiz_llm(text)
    quiz = parse_quiz(quiz_text)

    wrong = 0

    for q in quiz:
        print(f"\n{q['question']}")
        for opt in q["options"]:
            print(opt)

        ans = input("Enter your answer (A/B/C/D): ").upper()
        if ans != q["answer"]:
            wrong += 1

    # -------- FEEDBACK --------

    if wrong > 0:
        print("\n--- FEEDBACK ---")
        print(explain_again())
    else:
        print("\nExcellent understanding!")
