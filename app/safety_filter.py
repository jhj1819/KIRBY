"""
유아 안전 필터 모듈
— 하이브리드 챗봇의 '환각 제어' 개념을 멀티모달로 확장한 것
— LLM 응답이 유아에게 안전한지 2차 검증
"""

import os
from openai import OpenAI

from config.prompts import SAFETY_CHECK_PROMPT

BLOCKED_KEYWORDS = [
    # 한국어
    "죽", "살인", "자살", "섹스", "성관계", "마약", "담배", "술",
    # 영어
    "kill", "die", "sex", "drug", "suicide",
    # 일본어
    "殺", "死", "薬物",
    # 중국어
    "杀", "死", "毒品", "自杀"
]

SAFE_FALLBACK_RESPONSES = {
    "ko": "음, 그 이야기는 나중에 엄마아빠랑 같이 하면 어떨까? 다른 재미있는 이야기 해줄래?",
    "en": "Hmm, how about we talk about something fun instead? What's your favorite game?",
    "ja": "うーん、別の楽しい話をしようか？何が好き？",
    "zh": "嗯，我们聊点有趣的事情吧？你最喜欢什么游戏？"
}


def _get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def check_safety(response_text: str, language: str = "ko") -> dict:
    """
    LLM 응답의 유아 안전성 검증 (2단계)

    1단계: 키워드 기반 빠른 필터 (비용 0)
    2단계: LLM 기반 의미론적 필터 (키워드 통과 시)

    Args:
        response_text: 검증할 LLM 응답 텍스트
        language: 응답 언어 코드

    Returns:
        {
            "is_safe": True/False,
            "filtered_response": 안전한 경우 원본, 불안전한 경우 대체 응답,
            "filter_stage": "keyword" 또는 "llm" 또는 "passed"
        }
    """
    # 1단계: 키워드 필터
    for keyword in BLOCKED_KEYWORDS:
        if keyword in response_text.lower():
            return {
                "is_safe": False,
                "filtered_response": SAFE_FALLBACK_RESPONSES.get(language, SAFE_FALLBACK_RESPONSES["ko"]),
                "filter_stage": "keyword"
            }

    # 2단계: LLM 안전성 검증
    try:
        client = _get_client()
        if client:
            check_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "user", "content": SAFETY_CHECK_PROMPT.format(response=response_text)}
                ],
                max_tokens=10,
                temperature=0
            )
            verdict = check_response.choices[0].message.content.strip()

            if "UNSAFE" in verdict:
                return {
                    "is_safe": False,
                    "filtered_response": SAFE_FALLBACK_RESPONSES.get(language, SAFE_FALLBACK_RESPONSES["ko"]),
                    "filter_stage": "llm"
                }
    except Exception:
        pass  # LLM 검증 실패 시 통과시킴 (가용성 우선)

    return {
        "is_safe": True,
        "filtered_response": response_text,
        "filter_stage": "passed"
    }
