"""
KIRBY 핵심 파이프라인: STT → LLM (감정분석+의도인식+응답) → Safety Filter → TTS

이 파이프라인은 하이브리드 챗봇과 동일한 설계 철학을 멀티모달로 확장한 것:
- 하이브리드 챗봇: LLM 의도분석 → Rule-based 응답 제어 (텍스트 환각 차단)
- KIRBY: LLM 감정분석+응답 → Safety Filter 검증 (멀티모달 안전성 확보)
"""

from app.stt import transcribe
from app.llm import analyze_and_respond
from app.tts import synthesize
from app.safety_filter import check_safety
from app.conversation_logger import ConversationLogger


class KirbyPipeline:
    def __init__(self):
        self.conversation_history = []
        self.logger = ConversationLogger()

    def process(self, audio_path: str) -> dict:
        """
        음성 입력 → 전체 파이프라인 처리 → 음성 출력

        Args:
            audio_path: 입력 음성 파일 경로

        Returns:
            {
                "stt_text": "인식된 텍스트",
                "emotion": "감정",
                "intensity": 강도,
                "intent": "의도",
                "language": "언어",
                "response_text": "KIRBY 응답 텍스트",
                "audio_path": "응답 음성 파일 경로",
                "emotion_summary": "감정 요약",
                "safety": { 안전 필터 결과 }
            }
        """
        # Step 1: STT (음성 → 텍스트)
        stt_result = transcribe(audio_path)
        user_text = stt_result["text"]

        if not user_text.strip():
            return {
                "stt_text": "",
                "emotion": "중립",
                "intensity": 1,
                "intent": "일상_대화",
                "language": "ko",
                "response_text": "잘 안 들렸어. 다시 말해줄래?",
                "audio_path": synthesize("잘 안 들렸어. 다시 말해줄래?"),
                "emotion_summary": "음성 인식 실패",
                "safety": {"is_safe": True, "filter_stage": "skipped"}
            }

        # Step 2: LLM (감정 분석 + 의도 인식 + 응답 생성)
        llm_result = analyze_and_respond(user_text, self.conversation_history)

        # Step 3: Safety Filter (유아 안전성 검증)
        safety_result = check_safety(
            llm_result["response"],
            llm_result.get("detected_language", "ko")
        )
        final_response = safety_result["filtered_response"]

        # Step 4: TTS (텍스트 → 음성)
        audio_output = synthesize(final_response)

        # 대화 히스토리 저장
        self.conversation_history.append({
            "user": user_text,
            "assistant": llm_result
        })

        result_dict = {
            "stt_text": user_text,
            "emotion": llm_result["emotion"],
            "intensity": llm_result["intensity"],
            "intent": llm_result.get("intent", "일상_대화"),
            "language": llm_result.get("detected_language", "ko"),
            "response_text": final_response,
            "audio_path": audio_output,
            "emotion_summary": llm_result.get("emotion_summary", ""),
            "safety": safety_result
        }

        # Step 5: 대화 로깅
        self.logger.log_turn(result_dict)

        return result_dict

    def reset(self):
        """대화 히스토리 초기화 및 로그 저장"""
        self.logger.save()
        self.conversation_history = []
        self.logger = ConversationLogger()
