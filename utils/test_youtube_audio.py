from youtube_audio import download_audio

if __name__ == "__main__":
    url = input("Enter a YouTube URL: ")
    audio_path = download_audio(url)
    print("Audio downloaded to:", audio_path)
    