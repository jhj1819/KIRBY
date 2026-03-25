"""
KIRBY AI 유아 케어 인형 — 웹 데모
음성으로 대화하는 멀티모달 AI 파이프라인 프로토타입
"""

import gradio as gr
from dotenv import load_dotenv
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

# API 키 확인
if not os.getenv("OPENAI_API_KEY"):
    print("\n" + "=" * 60)
    print("❌ OPENAI_API_KEY가 설정되지 않았습니다!")
    print("=" * 60)
    print("\n설정 방법:")
    print("  1. .env.example 파일을 .env로 복사하세요")
    print("     cp .env.example .env")
    print("  2. .env 파일을 열어 API 키를 입력하세요")
    print("     OPENAI_API_KEY=sk-...")
    print("  3. 키가 없다면 발급받으세요:")
    print("     https://platform.openai.com/api-keys")
    print("\n" + "=" * 60 + "\n")
    sys.exit(1)

from app.pipeline import KirbyPipeline
from config.emotions import EMOTIONS, INTENSITY_LABELS

pipeline = KirbyPipeline()


def create_emotion_display(emotion: str, intensity: int, intent: str = "일상_대화") -> str:
    """감정 분석 결과를 시각적으로 표시"""
    info = EMOTIONS.get(emotion, EMOTIONS["중립"])
    bars = "█" * intensity + "░" * (5 - intensity)
    intensity_label = INTENSITY_LABELS.get(intensity, "")

    return f"""
### {info['emoji']} 감정: **{emotion}**
**강도**: {bars} ({intensity}/5 — {intensity_label})

### 🎯 의도: **{intent}**

> {info['description']}
"""


def chat(audio):
    """Gradio 콜백: 음성 입력 → KIRBY 파이프라인 → 결과 반환"""
    if audio is None:
        return None, "🎤 음성을 녹음해주세요!", "대기 중..."

    try:
        result = pipeline.process(audio)
    except EnvironmentError as e:
        return None, str(e), "API 키를 확인해주세요."
    except Exception as e:
        return None, f"오류가 발생했습니다: {e}", "다시 시도해주세요."

    emotion_display = create_emotion_display(
        result["emotion"], result["intensity"], result.get("intent", "일상_대화")
    )

    transcript_display = f"""
### 🎧 인식된 말
> "{result['stt_text']}"

### 🤖 KIRBY 응답
> "{result['response_text']}"

### 🛡️ 안전 필터
- 상태: {'✅ 안전' if result['safety']['is_safe'] else '⚠️ 필터링됨'}
- 단계: {result['safety']['filter_stage']}
"""

    return result["audio_path"], emotion_display, transcript_display


def reset_conversation():
    """대화 초기화"""
    log_path = pipeline.logger.save()
    pipeline.reset()
    save_msg = f" (로그 저장: {log_path})" if log_path else ""
    return None, f"대화가 초기화되었습니다.{save_msg}", "새 대화를 시작해주세요!"


# Gradio UI
with gr.Blocks(
    title="KIRBY AI 유아 케어 인형",
    theme=gr.themes.Soft()
) as demo:
    gr.Markdown("""
# 🧸 KIRBY — AI 유아 케어 인형
**다국어 음성 대화 멀티모달 AI 파이프라인 프로토타입**

음성으로 말해보세요! KIRBY가 감정을 분석하고 따뜻하게 대답해줍니다.
(한국어, 영어, 일본어, 중국어 지원)
""")

    with gr.Row():
        with gr.Column(scale=1):
            audio_input = gr.Audio(
                sources=["microphone"],
                type="filepath",
                label="🎤 음성 입력 (녹음 버튼을 누르세요)"
            )
            with gr.Row():
                submit_btn = gr.Button("🚀 KIRBY에게 보내기", variant="primary")
                reset_btn = gr.Button("🔄 대화 초기화")

        with gr.Column(scale=1):
            audio_output = gr.Audio(label="🔊 KIRBY 응답 음성", type="filepath")
            emotion_output = gr.Markdown(label="감정 분석", value="대기 중...")
            transcript_output = gr.Markdown(label="대화 내용", value="음성을 녹음해주세요!")

    submit_btn.click(
        fn=chat,
        inputs=[audio_input],
        outputs=[audio_output, emotion_output, transcript_output]
    )

    reset_btn.click(
        fn=reset_conversation,
        inputs=[],
        outputs=[audio_output, emotion_output, transcript_output]
    )

    gr.Markdown("""
---
### 📊 경쟁 제품 비교

| 구분 | **KIRBY** | 카티어스(CATIUS) | 리쿠 로봇 | 클로이 다솜 |
|---|---|---|---|---|
| 타겟층 | 맞벌이·다문화·유아 가정 | 2~6세 | 유아~초등 | 6+아동 |
| 언어지원 | **한국어 중심 다국어(4개)** | 한국어 | 한국어 | 한국어 |
| 감정인식 | **7가지 감정 + 강도 5단계** | 감성 대화 시나리오 | 없음 | 없음 |
| 의도인식 | **15가지 의도 분류** | 없음 | 없음 | 없음 |
| 안전필터 | **2단계 (키워드+LLM)** | 없음 | 없음 | 없음 |

---
**파이프라인**: 음성 → Whisper STT → GPT-4o (감정+의도 분석 + 응답생성) → Safety Filter → OpenAI TTS → 음성 출력

**안전 필터**: 키워드 기반 1차 필터 + LLM 기반 2차 의미론적 필터로 유아에게 부적절한 응답을 차단합니다.
이는 하이브리드 챗봇의 '환각 제어' 개념을 멀티모달 영역으로 확장한 것입니다.
""")

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)
