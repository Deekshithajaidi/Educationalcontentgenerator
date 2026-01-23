import os
import whisper

# --------------------------------------------------
# Resolve project root safely (works in Streamlit)
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)


def transcribe_audio(audio_path, save_path=None):
    """
    Transcribes an audio file using Whisper.

    Parameters:
        audio_path (str): Path to audio file
        save_path (str | None): Optional path to save transcript

    Returns:
        str: Transcribed text
    """

    # ---- Load Whisper model (medium is a good balance) ----
    model = whisper.load_model("base")

    # ---- Transcription ----
    result = model.transcribe(audio_path)
    text = result["text"].strip()

    # ---- Save transcript safely (if requested) ----
    if save_path:
        # Convert relative path to absolute project path
        absolute_save_path = os.path.join(PROJECT_ROOT, save_path)

        # Ensure directory exists
        os.makedirs(os.path.dirname(absolute_save_path), exist_ok=True)

        # Write transcript
        with open(absolute_save_path, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"Transcript saved at: {absolute_save_path}")

    return text

