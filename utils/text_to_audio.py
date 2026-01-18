import os
from openai import OpenAI
from openai import OpenAIError

client = OpenAI()

def generate_audio_from_text(text, filename="spoken_explanation.mp3"):
    os.makedirs("audio", exist_ok=True)
    output_path = os.path.join("audio", filename)

    try:
        response = client.audio.speech.create(
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=text
        )

        with open(output_path, "wb") as f:
            f.write(response.read())

        return output_path

    except OpenAIError as e:
        print("\nAudio generation failed due to API quota limits.")
        print(" This feature requires active OpenAI credits.")
        return None

