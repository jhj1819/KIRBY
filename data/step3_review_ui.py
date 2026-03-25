"""
Step 3: 라벨링 검수 UI (Label Studio / Prodigy 스타일)
- GPT가 자동 부여한 라벨을 사람이 확인하고 수정
- 진행률, 감정별 통계, 필터링, 검수 이력 등 현업 기능 포함

사용법:
    python data/step3_review_ui.py --input data/labeled/auto_labeled.csv
"""

import csv
import os
import sys
import argparse
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr

EMOTIONS = ["기쁨", "슬픔", "분노", "두려움", "놀람", "혐오", "중립"]
EMOTION_COLORS = {
    "기쁨": "#FFD700", "슬픔": "#4A90D9", "분노": "#E74C3C",
    "두려움": "#8E44AD", "놀람": "#F39C12", "혐오": "#27AE60", "중립": "#95A5A6"
}
EMOTION_EMOJIS = {
    "기쁨": "😊", "슬픔": "😢", "분노": "😠",
    "두려움": "😨", "놀람": "😲", "혐오": "🤢", "중립": "😐"
}
INTENTS = [
    "놀이_요청", "이야기_요청", "질문", "감정_표현", "인사",
    "식사_관련", "수면_관련", "가족_이야기", "친구_이야기", "학습_요청",
    "칭찬_요청", "도움_요청", "거부_표현", "신체_불편", "일상_대화"
]

CUSTOM_CSS = """
.main-text {
    font-size: 22px !important;
    line-height: 1.8 !important;
    padding: 20px !important;
    background: #f8f9fa !important;
    border-left: 4px solid #4A90D9 !important;
    border-radius: 8px !important;
    margin: 10px 0 !important;
}
.stat-box {
    text-align: center;
    padding: 8px;
    border-radius: 8px;
    font-weight: bold;
}
"""


class ReviewSession:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.rows = []
        self.current_idx = 0
        self.modified_count = 0
        self.load_csv()

    def load_csv(self):
        with open(self.csv_path, 'r', encoding='utf-8-sig') as f:
            self.rows = list(csv.DictReader(f))

    def save_csv(self):
        if not self.rows:
            return
        fieldnames = list(self.rows[0].keys())
        with open(self.csv_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.rows)

    def get_current(self):
        if not self.rows:
            return None
        return self.rows[self.current_idx]

    def get_stats(self):
        total = len(self.rows)
        reviewed = sum(1 for r in self.rows if r.get("reviewed") == "yes")
        return total, reviewed

    def get_emotion_stats(self):
        counts = {e: 0 for e in EMOTIONS}
        for r in self.rows:
            e = r.get("emotion", "중립")
            if e in counts:
                counts[e] += 1
        return counts

    def get_intent_stats(self):
        counts = {i: 0 for i in INTENTS}
        for r in self.rows:
            i = r.get("intent", "일상_대화")
            if i in counts:
                counts[i] += 1
        return counts

    def jump_to(self, idx):
        if 0 <= idx < len(self.rows):
            self.current_idx = idx

    def find_next_unreviewed(self):
        for i in range(self.current_idx + 1, len(self.rows)):
            if self.rows[i].get("reviewed") != "yes":
                self.current_idx = i
                return
        # 처음부터 다시
        for i in range(0, self.current_idx):
            if self.rows[i].get("reviewed") != "yes":
                self.current_idx = i
                return


def create_review_ui(csv_path: str):
    session = ReviewSession(csv_path)

    def build_progress_bar():
        total, reviewed = session.get_stats()
        pct = (reviewed / total * 100) if total > 0 else 0
        remaining = total - reviewed

        if pct < 30:
            color = "#E74C3C"
        elif pct < 70:
            color = "#F39C12"
        else:
            color = "#27AE60"

        return f"""
<div style="margin: 10px 0;">
  <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
    <span><b>검수 진행률</b></span>
    <span><b>{reviewed}</b> / {total} ({pct:.1f}%) — 남은 항목: {remaining}개</span>
  </div>
  <div style="background: #e0e0e0; border-radius: 10px; height: 20px; overflow: hidden;">
    <div style="background: {color}; width: {pct}%; height: 100%; border-radius: 10px; transition: width 0.3s;"></div>
  </div>
</div>
"""

    def build_text_display():
        row = session.get_current()
        if not row:
            return "<p>데이터 없음</p>"

        idx = session.current_idx + 1
        total = len(session.rows)
        reviewed_mark = "  [검수완료]" if row.get("reviewed") == "yes" else "  [미검수]"
        age = row.get("age", "?")
        gender = "여" if row.get("gender") == "F" else "남"

        return f"""
<div style="padding: 20px; background: #f8f9fa; border-left: 4px solid #4A90D9; border-radius: 8px; margin: 10px 0;">
  <div style="display: flex; justify-content: space-between; color: #666; font-size: 13px; margin-bottom: 12px;">
    <span>#{idx} / {total}{reviewed_mark}</span>
    <span>화자: {age}세 / {gender}</span>
  </div>
  <div style="font-size: 22px; line-height: 1.8; color: #1a1a1a;">
    "{row['text']}"
  </div>
</div>
"""

    def build_current_label():
        row = session.get_current()
        if not row:
            return ""
        e = row.get("emotion", "중립")
        emoji = EMOTION_EMOJIS.get(e, "😐")
        color = EMOTION_COLORS.get(e, "#95A5A6")
        intensity = row.get("intensity", 3)
        intent = row.get("intent", "일상_대화")

        return f"""
<div style="display: flex; gap: 12px; flex-wrap: wrap;">
  <div style="padding: 8px 16px; background: {color}22; border: 2px solid {color}; border-radius: 20px; font-size: 15px;">
    {emoji} <b>{e}</b> (강도 {intensity}/5)
  </div>
  <div style="padding: 8px 16px; background: #4A90D922; border: 2px solid #4A90D9; border-radius: 20px; font-size: 15px;">
    🎯 <b>{intent}</b>
  </div>
  <div style="padding: 8px 16px; background: #f0f0f0; border-radius: 20px; font-size: 13px; color: #666;">
    GPT 자동 라벨링 결과
  </div>
</div>
"""

    def build_emotion_stats():
        stats = session.get_emotion_stats()
        total = sum(stats.values())
        if total == 0:
            return ""

        rows_html = ""
        for e in EMOTIONS:
            count = stats[e]
            pct = count / total * 100
            emoji = EMOTION_EMOJIS[e]
            color = EMOTION_COLORS[e]
            rows_html += f"""
<div style="display: flex; align-items: center; margin: 3px 0; font-size: 13px;">
  <span style="width: 70px;">{emoji} {e}</span>
  <div style="flex: 1; background: #eee; border-radius: 4px; height: 16px; margin: 0 8px; overflow: hidden;">
    <div style="background: {color}; width: {pct}%; height: 100%; border-radius: 4px;"></div>
  </div>
  <span style="width: 60px; text-align: right;">{count} ({pct:.0f}%)</span>
</div>"""

        return f"""
<div style="padding: 12px; background: #fafafa; border-radius: 8px; border: 1px solid #e0e0e0;">
  <div style="font-weight: bold; margin-bottom: 8px; font-size: 14px;">감정 분포</div>
  {rows_html}
</div>"""

    def build_intent_stats():
        stats = session.get_intent_stats()
        total = sum(stats.values())
        if total == 0:
            return ""

        sorted_intents = sorted(stats.items(), key=lambda x: -x[1])
        top5 = sorted_intents[:5]

        rows_html = ""
        for intent, count in top5:
            pct = count / total * 100
            rows_html += f"""
<div style="display: flex; align-items: center; margin: 3px 0; font-size: 13px;">
  <span style="width: 90px;">{intent}</span>
  <div style="flex: 1; background: #eee; border-radius: 4px; height: 16px; margin: 0 8px; overflow: hidden;">
    <div style="background: #4A90D9; width: {pct}%; height: 100%; border-radius: 4px;"></div>
  </div>
  <span style="width: 60px; text-align: right;">{count} ({pct:.0f}%)</span>
</div>"""

        return f"""
<div style="padding: 12px; background: #fafafa; border-radius: 8px; border: 1px solid #e0e0e0;">
  <div style="font-weight: bold; margin-bottom: 8px; font-size: 14px;">의도 분포 (TOP 5)</div>
  {rows_html}
</div>"""

    def build_navigation_info():
        idx = session.current_idx + 1
        total = len(session.rows)
        return f"""
<div style="text-align: center; font-size: 18px; font-weight: bold; padding: 8px;">
  {idx} / {total}
</div>"""

    # --- 콜백 함수들 ---

    def get_all_outputs():
        row = session.get_current()
        emotion = row.get("emotion", "중립") if row else "중립"
        intensity = int(row.get("intensity", 3)) if row else 3
        intent = row.get("intent", "일상_대화") if row else "일상_대화"

        return (
            build_progress_bar(),
            build_text_display(),
            build_current_label(),
            emotion,
            intensity,
            intent,
            build_emotion_stats(),
            build_intent_stats(),
            build_navigation_info(),
        )

    def approve_and_next(emotion, intensity, intent):
        """현재 라벨 승인 (수정 없이 또는 수정 후) → 다음으로"""
        row = session.get_current()
        if row:
            row["emotion"] = emotion
            row["intensity"] = str(int(intensity))
            row["intent"] = intent
            row["reviewed"] = "yes"
            session.save_csv()

        if session.current_idx < len(session.rows) - 1:
            session.current_idx += 1

        return get_all_outputs()

    def reject_and_next(emotion, intensity, intent):
        """수정 후 저장 → 다음 미검수 항목으로 점프"""
        row = session.get_current()
        if row:
            row["emotion"] = emotion
            row["intensity"] = str(int(intensity))
            row["intent"] = intent
            row["reviewed"] = "yes"
            session.modified_count += 1
            session.save_csv()

        session.find_next_unreviewed()
        return get_all_outputs()

    def skip_next():
        if session.current_idx < len(session.rows) - 1:
            session.current_idx += 1
        return get_all_outputs()

    def go_prev():
        if session.current_idx > 0:
            session.current_idx -= 1
        return get_all_outputs()

    def jump_to_idx(idx_str):
        try:
            idx = int(idx_str) - 1
            session.jump_to(idx)
        except ValueError:
            pass
        return get_all_outputs()

    def jump_to_next_unreviewed():
        session.find_next_unreviewed()
        return get_all_outputs()

    def filter_by_emotion(emotion_filter):
        if emotion_filter == "전체":
            session.current_idx = 0
        else:
            for i, row in enumerate(session.rows):
                if row.get("emotion") == emotion_filter:
                    session.current_idx = i
                    break
        return get_all_outputs()

    # --- UI 구성 ---

    all_outputs_list = []

    with gr.Blocks(
        title="KIRBY 데이터 라벨링 검수",
        theme=gr.themes.Soft(),
        css=CUSTOM_CSS
    ) as demo:

        # 헤더
        gr.Markdown("""
# KIRBY — 데이터 라벨링 검수 도구
GPT-4o-mini가 자동 부여한 **감정/의도 라벨**을 검수합니다.
라벨이 맞으면 **승인**, 틀리면 수정 후 **수정&저장**을 누르세요.
""")

        # 진행률 바
        progress_bar = gr.HTML()

        with gr.Row():
            # ===== 왼쪽: 메인 작업 영역 =====
            with gr.Column(scale=3):

                # 텍스트 표시
                text_display = gr.HTML()

                # GPT 자동 라벨 표시
                current_label = gr.HTML()

                gr.Markdown("---")
                gr.Markdown("### 라벨 수정")

                # 감정 선택 (라디오 버튼)
                with gr.Row():
                    emotion_input = gr.Radio(
                        choices=EMOTIONS,
                        label="감정 분류",
                        value="중립",
                    )

                with gr.Row():
                    intensity_input = gr.Slider(
                        minimum=1, maximum=5, step=1,
                        label="감정 강도 (1: 아주 약함 ~ 5: 매우 강함)",
                        value=3
                    )

                intent_input = gr.Dropdown(
                    choices=INTENTS,
                    label="의도 분류",
                    value="일상_대화",
                )

                # 액션 버튼
                gr.Markdown("---")
                with gr.Row():
                    prev_btn = gr.Button("< 이전", size="sm")
                    approve_btn = gr.Button(
                        "승인 (다음으로) >",
                        variant="primary", size="lg"
                    )
                    reject_btn = gr.Button(
                        "수정 & 저장 >",
                        variant="secondary", size="lg"
                    )
                    skip_btn = gr.Button("건너뛰기 >", size="sm")

            # ===== 오른쪽: 통계 & 네비게이션 =====
            with gr.Column(scale=1):

                gr.Markdown("### 네비게이션")
                nav_info = gr.HTML()

                with gr.Row():
                    jump_input = gr.Textbox(
                        label="번호로 이동", placeholder="예: 42",
                        scale=2
                    )
                    jump_btn = gr.Button("이동", size="sm", scale=1)

                unreviewed_btn = gr.Button(
                    "다음 미검수 항목으로", variant="secondary", size="sm"
                )

                emotion_filter = gr.Dropdown(
                    choices=["전체"] + EMOTIONS,
                    label="감정별 필터",
                    value="전체"
                )
                filter_btn = gr.Button("필터 적용", size="sm")

                gr.Markdown("---")
                gr.Markdown("### 데이터 통계")
                emotion_stats = gr.HTML()
                intent_stats = gr.HTML()

        # outputs 리스트
        all_outputs = [
            progress_bar, text_display, current_label,
            emotion_input, intensity_input, intent_input,
            emotion_stats, intent_stats, nav_info
        ]
        label_inputs = [emotion_input, intensity_input, intent_input]

        # 이벤트 바인딩
        approve_btn.click(fn=approve_and_next, inputs=label_inputs, outputs=all_outputs)
        reject_btn.click(fn=reject_and_next, inputs=label_inputs, outputs=all_outputs)
        skip_btn.click(fn=skip_next, outputs=all_outputs)
        prev_btn.click(fn=go_prev, outputs=all_outputs)
        jump_btn.click(fn=jump_to_idx, inputs=[jump_input], outputs=all_outputs)
        unreviewed_btn.click(fn=jump_to_next_unreviewed, outputs=all_outputs)
        filter_btn.click(fn=filter_by_emotion, inputs=[emotion_filter], outputs=all_outputs)

        demo.load(fn=get_all_outputs, outputs=all_outputs)

    return demo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="KIRBY 라벨링 검수 UI")
    parser.add_argument("--input", default="data/labeled/auto_labeled.csv", help="검수할 CSV 경로")
    parser.add_argument("--port", type=int, default=7861, help="포트 (기본: 7861)")
    args = parser.parse_args()

    print("\n" + "=" * 50)
    print("  KIRBY 라벨링 검수 도구")
    print("  데이터: %s" % args.input)
    print("  접속: http://localhost:%d" % args.port)
    print("=" * 50 + "\n")

    demo = create_review_ui(args.input)
    demo.launch(server_name="127.0.0.1", server_port=args.port)
