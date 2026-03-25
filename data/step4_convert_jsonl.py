"""
Step 4: 검수 완료 데이터 → OpenAI 파인튜닝용 JSONL 변환
- reviewed=yes인 데이터만 추출하여 학습 형식으로 변환
- Train/Validation 분리 (기본 80:20)

사용법:
    python data/step4_convert_jsonl.py --input data/labeled/auto_labeled.csv
"""

import csv
import json
import os
import sys
import random
import argparse

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.prompts import KIRBY_SYSTEM_PROMPT


def build_training_entry(row: dict) -> dict:
    """CSV 한 행을 OpenAI 파인튜닝 JSONL 한 줄로 변환"""
    user_text = row["text"]

    # KIRBY가 출력해야 할 JSON 응답
    assistant_response = {
        "emotion": row["emotion"],
        "intensity": int(row["intensity"]),
        "intent": row["intent"],
        "detected_language": "ko" if row.get("language", "KOR") == "KOR" else row.get("language", "ko"),
        "response": "",  # 파인튜닝 시 GPT가 학습할 응답 (비워두면 GPT가 자유 생성)
        "emotion_summary": f"{row['emotion']} 감정 ({row['intensity']}/5)"
    }

    return {
        "messages": [
            {"role": "system", "content": KIRBY_SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": json.dumps(assistant_response, ensure_ascii=False)}
        ]
    }


def convert_to_jsonl(input_path: str, output_dir: str, train_ratio: float = 0.8):
    """검수 완료 CSV → Train/Validation JSONL 파일 생성"""

    # CSV 읽기 (reviewed=yes만)
    with open(input_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = [r for r in reader if r.get("reviewed", "no") == "yes"]

    if not rows:
        # reviewed 필터 없이 전체 사용 (검수 전이라도 테스트 가능)
        with open(input_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        print(f"(reviewed=yes 데이터 없음, 전체 {len(rows)}개 사용)")

    print(f"변환 대상: {len(rows)}개")

    # 셔플 후 분리
    random.seed(42)
    random.shuffle(rows)
    split_idx = int(len(rows) * train_ratio)
    train_rows = rows[:split_idx]
    val_rows = rows[split_idx:]

    os.makedirs(output_dir, exist_ok=True)

    # Train JSONL
    train_path = os.path.join(output_dir, "train.jsonl")
    with open(train_path, 'w', encoding='utf-8') as f:
        for row in train_rows:
            entry = build_training_entry(row)
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # Validation JSONL
    val_path = os.path.join(output_dir, "validation.jsonl")
    with open(val_path, 'w', encoding='utf-8') as f:
        for row in val_rows:
            entry = build_training_entry(row)
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"\n생성 완료:")
    print(f"  Train:      {train_path} ({len(train_rows)}개)")
    print(f"  Validation: {val_path} ({len(val_rows)}개)")
    print(f"\n파인튜닝 실행 명령어:")
    print(f"  openai api fine_tuning.jobs.create \\")
    print(f"    -t {train_path} \\")
    print(f"    -v {val_path} \\")
    print(f"    -m gpt-4o-mini-2024-07-18")

    # 데이터 통계
    emotion_counts = {}
    intent_counts = {}
    for row in rows:
        emotion_counts[row["emotion"]] = emotion_counts.get(row["emotion"], 0) + 1
        intent_counts[row["intent"]] = intent_counts.get(row["intent"], 0) + 1

    print(f"\n--- 데이터 분포 ---")
    print(f"감정 분포:")
    for k, v in sorted(emotion_counts.items(), key=lambda x: -x[1]):
        bar = "#" * v
        print(f"  {k:6s}: {bar} ({v})")
    print(f"의도 분포:")
    for k, v in sorted(intent_counts.items(), key=lambda x: -x[1]):
        bar = "#" * v
        print(f"  {k:10s}: {bar} ({v})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="파인튜닝용 JSONL 변환")
    parser.add_argument("--input", default="data/labeled/auto_labeled.csv", help="라벨링 CSV 경로")
    parser.add_argument("--output_dir", default="data/finetuning", help="JSONL 출력 폴더")
    parser.add_argument("--train_ratio", type=float, default=0.8, help="Train 비율 (기본 0.8)")
    args = parser.parse_args()

    convert_to_jsonl(args.input, args.output_dir, args.train_ratio)
