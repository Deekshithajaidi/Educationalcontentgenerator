 # Educational Content Generator from Huge Information Sets

An AI-powered educational system that ingests large, multi-modal information sources and generates **grounded, structured, and learner-personalized study material** such as notes, quizzes, flashcards, and optional audio explanations.

---

## 🚀 Project Overview

With the rapid growth of educational content across PDFs, scanned documents, websites, videos, and audio lectures, learners often struggle to extract reliable and well-structured study material. Existing tools frequently generate surface-level summaries or hallucinated information.

This project addresses these challenges by:

* Supporting **multi-modal content ingestion**
* Enforcing **grounded generation** (strictly source-based by default)
* Providing **learner-level personalization**
* Producing **pedagogically useful outputs** for learning and revision

---

## ✨ Key Features

* 📄 **Multi-Modal Input Support**

  * Digital PDFs
  * Scanned PDFs (OCR-enabled)
  * Websites (HTML)
  * Audio files
  * Video files & YouTube links

* 🔎 **Unified Text Representation**

  * All inputs are converted into a single text format for consistent processing

* 🧠 **Grounded Content Generation**

  * Structured study notes (Definition, Explanation, Key Points)
  * Quiz generation with feedback
  * Flashcards for revision

* 🎓 **Learner-Level Personalization**

  * Beginner
  * Intermediate
  * Advanced

* 🔐 **Responsible AI Design**

  * External knowledge is added only upon explicit user request
  * Low-temperature, constrained prompts to reduce hallucinations

* 🔊 **Optional Accessibility Support**

  * Audio explanation generation from text

---

## 🏗️ System Architecture (High-Level)

```
Input Source
   ↓
Data Ingestion & Preprocessing
   ↓
Unified Text Representation
   ↓
Grounded LLM Generation
   ↓
Notes | Quiz | Flashcards | Audio
```

---

## 🛠️ Tech Stack

### Programming Language

* Python 3.x

### Libraries & Tools

| Purpose                | Library                        |
| ---------------------- | ------------------------------ |
| PDF text extraction    | pypdf                          |
| OCR for scanned PDFs   | pytesseract, pdf2image, Pillow |
| Website scraping       | requests, BeautifulSoup        |
| YouTube audio download | yt-dlp                         |
| Video/audio processing | ffmpeg                         |
| Speech-to-text         | Whisper                        |
| LLM-based generation   | OpenAI API                     |

---

## 📁 Project Structure

```
EducationalContentGenerator/
│
├── main.py
├── utils/
│   ├── pdf_reader.py
│   ├── ocr_reader.py
│   ├── web_reader.py
│   ├── youtube_audio.py
│   ├── video_audio.py
│   ├── transcriber.py
│   └── text_to_audio.py
│
├── transcripts/
├── audio/
└── README.md
```

---

## ▶️ How to Run

1. **Clone the repository**

```bash
git clone <repository-url>
cd EducationalContentGenerator
```

2. **Install system dependencies (macOS)**

```bash
brew install tesseract poppler ffmpeg
```

3. **Install Python dependencies**

```bash
pip install pytesseract pillow pdf2image pypdf requests beautifulsoup4 yt-dlp whisper openai
```

4. **Set OpenAI API key (for generation features)**

```bash
export OPENAI_API_KEY="your_api_key_here"
```

5. **Run the application**

```bash
python main.py
```

---

## 🧪 Example Workflow

1. Select learner level (Beginner / Intermediate / Advanced)
2. Choose input type (PDF, website, video, etc.)
3. System extracts and preprocesses content
4. Structured notes are generated
5. Optional expanded explanation (y/n)
6. Quiz with feedback
7. Optional flashcards (front → back)
8. Optional audio explanation

---

## 📸 Sample Outputs

* Structured study notes
* Multiple-choice quizzes with answers
* Interactive flashcards
* Audio explanation files

---

## 🎯 Project Objectives

* Automate ingestion of diverse educational content formats
* Convert heterogeneous inputs into a unified text representation
* Generate grounded, structured study material
* Personalize outputs based on learner level
* Support assessment and revision through quizzes and flashcards

---

## ⚠️ Limitations

* Live LLM generation requires a valid API key
* OCR accuracy depends on scan quality
* Terminal-based interface (no GUI)

---

## 🔮 Future Enhancements

* Curriculum / syllabus mapping
* Learning analytics and progress tracking
* Export to PDF / PPT / CSV
* Integration with LMS platforms
* Local open-source LLM fallback

---

## 👩‍💻👨‍💻 Contributors

* Project developed as part of an academic review and evaluation

---

## 📜 License

This project is intended for academic and educational use.

---

> *A responsible, grounded, and learner-centric approach to AI-powered education.*
