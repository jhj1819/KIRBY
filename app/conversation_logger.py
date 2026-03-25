"""
대화 로깅 모듈
제안서의 데이터 라벨링 스키마에 맞춰 대화를 기록
향후 모델 학습 데이터로 활용 가능
"""

import json
import os
import uuid
from datetime import datetime

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)


class ConversationLogger:
    def __init__(self):
        self.session_id = f"SESSION_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        self.turns = []
        self.turn_count = 0

    def log_turn(self, result: dict, audio_duration_sec: float = 0):
        """
        한 턴의 대화를 제안서 라벨링 스키마에 맞춰 기록

        스키마: 대화ID, 시나리오, 대화방식, 음성길이, 발화수, 환경, 나이, 감정
        """
        self.turn_count += 1

        entry = {
            # 제안서 스키마 필드
            "conversation_id": self.session_id,
            "turn_id": f"{self.session_id}_T{self.turn_count:03d}",
            "scenario": result.get("intent", "일상_대화"),
            "mode": "1:1",
            "audio_duration_sec": round(audio_duration_sec, 1),
            "turn_number": self.turn_count,
            "environment": "indoor",
            "age_group": "3-7",
            "emotion": result.get("emotion", "중립"),
            "emotion_intensity": result.get("intensity", 3),

            # 추가 분석 필드
            "intent": result.get("intent", "일상_대화"),
            "detected_language": result.get("language", "ko"),
            "user_text": result.get("stt_text", ""),
            "kirby_response": result.get("response_text", ""),
            "safety_status": result.get("safety", {}).get("is_safe", True),
            "safety_filter_stage": result.get("safety", {}).get("filter_stage", ""),
            "timestamp": datetime.now().isoformat()
        }

        self.turns.append(entry)
        return entry

    def save(self):
        """세션 종료 시 전체 대화 로그를 JSON으로 저장"""
        if not self.turns:
            return None

        log_data = {
            "session_id": self.session_id,
            "total_turns": self.turn_count,
            "start_time": self.turns[0]["timestamp"],
            "end_time": self.turns[-1]["timestamp"],
            "languages_used": list(set(t["detected_language"] for t in self.turns)),
            "emotions_detected": list(set(t["emotion"] for t in self.turns)),
            "intents_detected": list(set(t["intent"] for t in self.turns)),
            "turns": self.turns
        }

        filepath = os.path.join(LOG_DIR, f"{self.session_id}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)

        return filepath

    def reset(self):
        """새 세션 시작"""
        self.save()
        self.__init__()
