"""
KIRBY 감정 분류 체계
- 7가지 기본 감정 (Ekman 기반)
- 각 감정별 강도 1~5단계
"""

EMOTIONS = {
    "기쁨": {
        "emoji": "😊",
        "color": "#FFD700",
        "description": "즐거움, 행복, 만족감"
    },
    "슬픔": {
        "emoji": "😢",
        "color": "#4A90D9",
        "description": "우울함, 외로움, 실망"
    },
    "분노": {
        "emoji": "😠",
        "color": "#E74C3C",
        "description": "화남, 짜증, 불만"
    },
    "두려움": {
        "emoji": "😨",
        "color": "#8E44AD",
        "description": "무서움, 불안, 걱정"
    },
    "놀람": {
        "emoji": "😲",
        "color": "#F39C12",
        "description": "놀람, 충격, 의외"
    },
    "혐오": {
        "emoji": "🤢",
        "color": "#27AE60",
        "description": "싫음, 거부감"
    },
    "중립": {
        "emoji": "😐",
        "color": "#95A5A6",
        "description": "특별한 감정 없음, 일상적 대화"
    }
}

INTENSITY_LABELS = {
    1: "아주 약함",
    2: "약함",
    3: "보통",
    4: "강함",
    5: "매우 강함"
}

SUPPORTED_LANGUAGES = {
    "ko": "한국어",
    "en": "English",
    "ja": "日本語",
    "zh": "中文"
}
