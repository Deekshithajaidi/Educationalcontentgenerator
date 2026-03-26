import yt_dlp
import os

def download_audio(youtube_url, output_path="audio"):
    os.makedirs(output_path, exist_ok=True)

    ydl_opts = {
        "format": "bestaudio[ext=m4a]/bestaudio/best",
        "outtmpl": f"{output_path}/%(id)s.%(ext)s",

        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "wav",
        }],

        "quiet": False,

        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        },

        "extractor_args": {
            "youtube": {
                "player_client": ["android"]
            }
        },

        "noplaylist": True,
        "source_address": "0.0.0.0"
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(youtube_url, download=True)
        return f"{output_path}/{info['id']}.wav"
    