"""
Step 2: GPT 보조 자동 라벨링
- Step 1에서 추출한 텍스트에 GPT-4o-mini로 감정/의도 라벨을 자동 부여
- 자동 라벨링 결과는 "초안"이며, Step 3에서 사람이 검수해야 함

사용법:
    python data/step2_auto_label.py --input data/raw/parsed_aihub.csv
"""

import csv
import json
import os
import sys
import time
import argparse
from pathlib import Path

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI

AUTO_LABEL_PROMPT = """다음 아동 발화 텍스트를 분석하여 감정과 의도를 분류해주세요.

## 감정 (7가지 중 택 1)
기쁨, 슬픔, 분노, 두려움, 놀람, 혐오, 중립

## 의도 (15가지 중 택 1)
놀이_요청, 이야기_요청, 질문, 감정_표현, 인사, 식사_관련, 수면_관련,
가족_이야기, 친구_이야기, 학습_요청, 칭찬_요청, 도움_요청, 거부_표현, 신체_불편, 일상_대화

## 감정 강도 (1~5)
1: 아주 약함, 2: 약함, 3: 보통, 4: 강함, 5: 매우 강함

## 발화 텍스트
"{text}"

## 응답 형식 (JSON만 출력)
{{"emotion": "감정", "intensity": 강도, "intent": "의도"}}"""


def auto_label_single(client: OpenAI, text: str) -> dict:
    """텍스트 하나에 대해 GPT로 감정/의도 자동 라벨링"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": AUTO_LABEL_PROMPT.format(text=text)}
            ],
            temperature=0,
            max_tokens=100,
            response_format={"type": "json_object"}
        )
        result = json.loads(response.choices[0].message.content)
        result.setdefault("emotion", "중립")
        result.setdefault("intensity", 3)
        result.setdefault("intent", "일상_대화")
        return result
    except Exception as e:
        print(f"  라벨링 실패: {e}")
        return {"emotion": "중립", "intensity": 3, "intent": "일상_대화"}


def auto_label_batch(input_path: str, output_path: str, limit: int = 0):
    """CSV 파일의 텍스트들을 일괄 자동 라벨링"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")
        return

    client = OpenAI(api_key=api_key)

    # 입력 CSV 읽기
    with open(input_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if limit > 0:
        rows = rows[:limit]

    print(f"자동 라벨링 시작: {len(rows)}개 텍스트")
    print(f"예상 비용: 약 ${len(rows) * 0.001:.2f} (GPT-4o-mini 기준)\n")

    labeled_rows = []
    for i, row in enumerate(rows):
        text = row.get("text", "").strip()
        if not text:
            continue

        result = auto_label_single(client, text)

        labeled_row = {
            "id": i + 1,
            "text": text,
            "emotion": result["emotion"],
            "intensity": result["intensity"],
            "intent": result["intent"],
            "language": row.get("language", "KOR"),
            "age": row.get("age", ""),
            "gender": row.get("gender", ""),
            "source": "aihub",
            "auto_labeled": "yes",
            "reviewed": "no",
        }
        labeled_rows.append(labeled_row)

        if (i + 1) % 10 == 0:
            print(f"  진행: {i + 1}/{len(rows)} - 마지막: [{result['emotion']}] {text[:30]}...")

        time.sleep(0.1)  # API 속도 제한 방지

    # 결과 저장
    if labeled_rows:
        fieldnames = list(labeled_rows[0].keys())
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(labeled_rows)

    print(f"\n완료! {len(labeled_rows)}개 라벨링 → {output_path}")
    print("다음 단계: python data/step3_review_ui.py 로 검수하세요")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GPT 보조 자동 라벨링")
    parser.add_argument("--input", required=True, help="Step 1에서 생성한 CSV 경로")
    parser.add_argument("--output", default="data/labeled/auto_labeled.csv", help="출력 CSV 경로")
    parser.add_argument("--limit", type=int, default=0, help="처리할 최대 개수 (0=전체)")
    args = parser.parse_args()

    auto_label_batch(args.input, args.output, args.limit)
