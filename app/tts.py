"""OpenAI TTS API를 이용한 TTS (Text-to-Speech) 모듈"""

import os
import uuid
from openai import OpenAI

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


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


def synthesize(text: str, voice: str = "nova") -> str:
    """
    텍스트를 음성으로 변환

    Args:
        text: 음성으로 변환할 텍스트
        voice: 음성 종류 ("nova": 따뜻한 여성, "shimmer": 부드러운 여성, "echo": 차분한 남성)

    Returns:
        생성된 음성 파일 경로 (.mp3)
    """
    client = _get_client()

    output_path = os.path.join(OUTPUT_DIR, f"kirby_response_{uuid.uuid4().hex[:8]}.mp3")

    response = client.audio.speech.create(
        model="tts-1",
        voice=voice,
        input=text,
        speed=0.95
    )

    response.stream_to_file(output_path)
    return output_path
