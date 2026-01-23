from utils.transcriber import transcribe_audio

if __name__ == "__main__":
    audio_path = "audio/YbWjx3LUc0U.wav"
    text = transcribe_audio(audio_path)
    print("\n--- TRANSCRIPT ---\n")
    print(text[:1000])  # print first 1000 characters only
    
