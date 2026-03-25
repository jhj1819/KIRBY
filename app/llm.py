"""GPT-4o를 이용한 감정 분석 + 의도 인식 + 유아 맞춤 응답 생성 모듈"""

import json
import os
from openai import OpenAI

from config.prompts import KIRBY_SYSTEM_PROMPT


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


def analyze_and_respond(user_text: str, conversation_history: list = None) -> dict:
    """
    사용자 텍스트를 분석하여 감정 분류 + 의도 인식 + 유아 맞춤 응답 생성

    Args:
        user_text: STT로 변환된 아이의 말
        conversation_history: 이전 대화 기록 (멀티턴 지원용)

    Returns:
        {
            "emotion": "감정 종류",
            "intensity": 감정 강도 (1~5),
            "intent": "의도 종류",
            "detected_language": "언어 코드",
            "response": "KIRBY의 답변",
            "emotion_summary": "감정 요약"
        }
    """
    client = _get_client()

    messages = [{"role": "system", "content": KIRBY_SYSTEM_PROMPT}]

    if conversation_history:
        for entry in conversation_history[-6:]:
            messages.append({"role": "user", "content": entry["user"]})
            messages.append({"role": "assistant", "content": json.dumps(entry["assistant"], ensure_ascii=False)})

    messages.append({"role": "user", "content": user_text})

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        temperature=0.7,
        max_tokens=300,
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)

    result.setdefault("emotion", "중립")
    result.setdefault("intensity", 3)
    result.setdefault("intent", "일상_대화")
    result.setdefault("detected_language", "ko")
    result.setdefault("response", "안녕! 무슨 이야기 해줄래?")
    result.setdefault("emotion_summary", "")

    return result
