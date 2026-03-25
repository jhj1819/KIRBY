"""
Step 1: AI Hub 아동 음성 JSON 데이터 파싱
- 원본 JSON에서 텍스트, 화자 정보 등을 추출하여 CSV로 정리
- 감정/의도 라벨은 아직 없는 상태 (Step 2에서 추가)

사용법:
    python data/step1_parse_aihub.py --input_dir "라벨링데이터 폴더 경로"
"""

import json
import os
import csv
import argparse
from pathlib import Path


def parse_aihub_json(filepath: str) -> dict:
    """AI Hub JSON 한 파일에서 필요한 정보 추출"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return {
        "file_id": Path(filepath).stem,
        "text": data.get("Transcription", {}).get("LabelText", ""),
        "age": data.get("Speaker", {}).get("Age", ""),
        "age_group": data.get("Speaker", {}).get("AgeGroup", ""),
        "gender": data.get("Speaker", {}).get("Gender", ""),
        "region": data.get("Speaker", {}).get("Region", ""),
        "recording_env": data.get("Environment", {}).get("RecordingEnviron", ""),
        "noise_env": data.get("Environment", {}).get("NoiseEnviron", ""),
        "audio_length_sec": data.get("File", {}).get("FileLength", ""),
        "audio_filename": data.get("File", {}).get("FileName", ""),
        "recording_date": data.get("Basic", {}).get("RecordingDate", ""),
        "language": data.get("Basic", {}).get("Language", "KOR"),
        "quality": data.get("Other", {}).get("QualityStatus", ""),
    }


def scan_and_parse(input_dir: str, output_path: str):
    """폴더 내 모든 JSON 파일을 스캔하여 CSV로 저장"""
    records = []
    json_files = list(Path(input_dir).rglob("*.json"))

    print(f"발견된 JSON 파일: {len(json_files)}개")

    for i, filepath in enumerate(json_files):
        try:
            record = parse_aihub_json(str(filepath))
            if record["text"].strip():
                records.append(record)
        except Exception as e:
            print(f"  파싱 실패: {filepath.name} - {e}")

        if (i + 1) % 100 == 0:
            print(f"  처리 중... {i + 1}/{len(json_files)}")

    # CSV 저장
    if records:
        fieldnames = list(records[0].keys())
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

    print(f"\n완료! {len(records)}개 텍스트 추출 → {output_path}")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Hub 아동 음성 JSON 파싱")
    parser.add_argument("--input_dir", required=True, help="AI Hub JSON 파일이 있는 폴더 경로")
    parser.add_argument("--output", default="data/raw/parsed_aihub.csv", help="출력 CSV 경로")
    args = parser.parse_args()

    scan_and_parse(args.input_dir, args.output)
