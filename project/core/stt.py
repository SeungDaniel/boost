from typing import Optional

from openai import OpenAI

from project.config import get_settings


def transcribe_audio(file_path: str) -> Optional[str]:
    """
    Placeholder Whisper STT call. Caller should download Telegram file to disk first.
    """
    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)
    with open(file_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(model="whisper-1", file=audio_file)
        return result.text
