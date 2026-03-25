"""Whisper API를 이용한 STT (Speech-to-Text) 모듈"""

import os
from openai import OpenAI


def _get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "\n❌ OPENAI_API_KEY가 설정되지 않았습니다!\n"
            "1. .env.example 파일을 .env로 복사하세요: cp .env.example .env\n"
            "2. .env 파일에 OpenAI API 키를 입력하세요\n"
            "3. 키가 없다면 https://platform.openai.com/api-keys 에서 발급받으세요\n"
        )
    return OpenAI(api_key=api_key)


def transcribe(audio_path: str) -> dict:
    """
    음성 파일을 텍스트로 변환

    Args:
        audio_path: 음성 파일 경로 (.wav, .mp3, .m4a 등)

    Returns:
        {
            "text": "변환된 텍스트",
            "language": "감지된 언어 코드"
        }
    """
    client = _get_client()

    with open(audio_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="verbose_json"
        )

    return {
        "text": transcript.text,
        "language": getattr(transcript, "language", "ko")
    }
