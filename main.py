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

def generate_structured_notes_llm(text, level):
    prompt = f"""
You are given educational text.

LEARNER LEVEL: {level}

TASK:
Create structured study notes with:
1. Definition
2. Explanation
3. Key Points

ADJUST DEPTH AND LANGUAGE BASED ON LEARNER LEVEL:
- Beginner: simple language, basic explanations
- Intermediate: moderate depth, some technical terms
- Advanced: concise and technical

RULES:
- Use ONLY information present in the text
- Do NOT add external knowledge
- Do NOT invent facts
- Ignore narration, jokes, or filler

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

def generate_external_explanation_llm(text, level):
    prompt = f"""
A student has studied the following content and has explicitly requested
additional explanation beyond the provided material.

LEARNER LEVEL: {level}

TASK:
- Explain the topic in more depth
- Adjust explanation based on learner level
- You MAY use general background knowledge
- Keep it educational and accurate

STUDIED CONTENT:
{text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an educational tutor providing additional explanation."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# ---------------- QUIZ GENERATION (FIXED) ----------------

def generate_quiz_llm(text, level):
    prompt = f"""
Create EXACTLY 2 multiple-choice questions (MCQs) based ONLY on the text below.

RULES:
- Test conceptual understanding
- 4 options (A, B, C, D)
- EXACTLY ONE correct answer
- Do NOT add external knowledge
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

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an educational quiz generator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# ---------------- FLASHCARD GENERATION ----------------

def generate_flashcards_llm(text, level):
    prompt = f"""
Create flashcards from the educational text below.

LEARNER LEVEL: {level}

RULES:
- Adjust difficulty and wording based on learner level
- Use ONLY information present in the text
- Do NOT add external knowledge
- Do NOT invent facts

FORMAT:

Q: <question>
A: <answer>

TEXT:
{text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an educational flashcard generator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# ---------------- PARSERS ----------------

def parse_quiz(quiz_text):
    blocks = quiz_text.strip().split("\n\n")
    quiz = []

    for block in blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]

        question = None
        options = []
        answer = None

        for line in lines:
            if line.startswith("Q"):
                question = line
            elif line.startswith(("A.", "B.", "C.", "D.")):
                options.append(line)
            elif line.lower().startswith("answer"):
                answer = line.split(":")[-1].strip()

        if question and len(options) == 4 and answer:
            quiz.append({
                "question": question,
                "options": options,
                "answer": answer
            })

    return quiz


def parse_flashcards(flashcard_text):
    cards = []
    blocks = flashcard_text.strip().split("\n\n")

    for block in blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if len(lines) >= 2:
            cards.append({
                "question": lines[0].replace("Q:", "").strip(),
                "answer": lines[1].replace("A:", "").strip()
            })

    return cards


def explain_again():
    return (
        "Some answers were incorrect. Please review the explanation above "
        "and use the flashcards for revision."
    )


# ---------------- MAIN EXECUTION ----------------

if __name__ == "__main__":

    print("\nChoose learner level:")
    print("1. Beginner")
    print("2. Intermediate")
    print("3. Advanced")

    level_choice = input("Enter choice (1/2/3): ")

    level_map = {
        "1": "Beginner",
        "2": "Intermediate",
        "3": "Advanced"
    }

    learner_level = level_map.get(level_choice, "Beginner")

    print("\nChoose input type:")
    print("1. YouTube Video")
    print("2. Local Video File")
    print("3. PDF Document")
    print("4. Website URL")
    print("5. Audio File")

    choice = input("Enter choice (1/2/3/4/5): ")

    if choice == "1":
        audio_path = download_audio(input("Enter YouTube URL: "))
        text = transcribe_audio(audio_path)

    elif choice == "2":
        audio_path = extract_audio_from_video(input("Enter video file path: "))
        text = transcribe_audio(audio_path)

    elif choice == "3":
        text = extract_text_from_pdf(input("Enter PDF file path: "))

    elif choice == "4":
        text = extract_text_from_website(input("Enter website URL: "))

    elif choice == "5":
        text = transcribe_audio(input("Enter audio file path: "))

    else:
        print("Invalid choice.")
        exit()

    # -------- STRUCTURED NOTES --------

    print("\n--- STRUCTURED STUDY NOTES ---")
    structured_notes = generate_structured_notes_llm(text, learner_level)
    print(structured_notes)

    # -------- OPTIONAL EXPLANATION --------

    expanded = None
    if input("\nDo you want an expanded explanation? (y/n): ").lower() == "y":
        expanded = generate_external_explanation_llm(text, learner_level)
        print("\n--- EXPANDED EXPLANATION ---")
        print(expanded)

    # -------- OPTIONAL AUDIO --------

    if input("\nDo you want an audio explanation? (y/n): ").lower() == "y":
        audio_text = expanded if expanded else structured_notes
        audio_file = generate_audio_from_text(audio_text)
        if audio_file:
            print(f"Audio saved at: {audio_file}")
        else:
            print("Audio could not be generated.")

    # -------- QUIZ --------

    print("\n--- QUIZ ---")
    quiz = parse_quiz(generate_quiz_llm(text))
    wrong = 0

    if not quiz:
        print("Quiz could not be generated at this time.")
    else:
        for q in quiz:
            print(f"\n{q['question']}")
            for opt in q["options"]:
                print(opt)
            if input("Answer (A/B/C/D): ").upper() != q["answer"]:
                wrong += 1

        if wrong:
            print("\n--- FEEDBACK ---")
            print(explain_again())
        else:
            print("\nExcellent understanding!")

    # -------- OPTIONAL FLASHCARDS --------

    if input("\nDo you want flashcards for revision? (y/n): ").lower() == "y":
        print("\n--- FLASHCARDS ---")
        cards = parse_flashcards(generate_flashcards_llm(text, learner_level))
        for i, c in enumerate(cards, 1):
            print(f"\nFlashcard {i}")
            print(f"FRONT: {c['question']}")
            input("Press Enter to flip...")
            print(f"BACK: {c['answer']}")
