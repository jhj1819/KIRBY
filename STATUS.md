# KIRBY 프로젝트 현재 진행 상태

> 최종 업데이트: 2026-03-24

---

## 전체 진행률: 약 65%

```
코드 구현    ████████████████████ 100%
데모 검증    ██░░░░░░░░░░░░░░░░░░  10%  ← 실행은 가능, 실제 동작 테스트 미완
데이터 라벨링 ████████░░░░░░░░░░░░  40%  ← 550/2343 자동 라벨링, 검수 미진행
파인튜닝     ░░░░░░░░░░░░░░░░░░░░   0%
스크린샷/데모 ░░░░░░░░░░░░░░░░░░░░   0%
```

---

## 완료된 항목

### 1. 메인 파이프라인 코드 (100%)
- [x] `app/stt.py` — Whisper STT (음성→텍스트)
- [x] `app/llm.py` — GPT-4o 감정(7종)+의도(15종) 분석+응답 생성
- [x] `app/tts.py` — OpenAI TTS (텍스트→음성)
- [x] `app/safety_filter.py` — 2단계 안전 필터 (키워드+LLM)
- [x] `app/conversation_logger.py` — 대화 로깅 (제안서 스키마)
- [x] `app/pipeline.py` — 전체 파이프라인 통합
- [x] `app/main.py` — Gradio 웹 데모 UI

### 2. 설정 파일 (100%)
- [x] `config/emotions.py` — 7가지 감정 + 4개 언어(ko/en/ja/zh)
- [x] `config/intents.py` — 15가지 의도 분류
- [x] `config/prompts.py` — 시스템 프롬프트 (감정+의도 멀티태스킹)

### 3. 데이터 라벨링 파이프라인 코드 (100%)
- [x] `data/step1_parse_aihub.py` — AI Hub JSON 파싱
- [x] `data/step2_auto_label.py` — GPT 자동 라벨링
- [x] `data/step3_review_ui.py` — 검수 UI (Label Studio 스타일)
- [x] `data/step4_convert_jsonl.py` — 파인튜닝 JSONL 변환

### 4. 데이터 처리 (부분 완료)
- [x] AI Hub 데이터 파싱: 2,343개 텍스트 추출 완료
- [x] GPT 자동 라벨링: 550개 완료 (기쁨 228, 중립 164, 슬픔 96, 놀람 42, 두려움 11, 분노 5, 혐오 4)
- [ ] 나머지 1,793개 라벨링 (필요시 추가 가능)

### 5. 프로젝트 문서 (100%)
- [x] README.md — 프로젝트 소개
- [x] GUIDE.md — 기술 가이드 (아키텍처, 코드 설명)
- [x] PORTFOLIO.md — 포트폴리오용 문서
- [x] .env.example, .gitignore, requirements.txt

### 6. 모듈 테스트 (완료)
- [x] config 모듈 3개 import 정상
- [x] Safety filter 키워드 차단 동작 확인
- [x] Safety filter 안전 통과 동작 확인
- [x] ConversationLogger 턴 기록 + JSON 저장 확인

---

## 미완료 항목

### 1. 데모 동작 검증 (미완)
- [ ] `python -m app.main` 실행 후 Gradio UI 접속
- [ ] 마이크 녹음 → Whisper STT → GPT 분석 → TTS 응답 전체 흐름 테스트
- [ ] 한국어, 영어 각 1회 이상 테스트
- [ ] 안전 필터 실제 동작 테스트
- [ ] 데모 스크린샷 캡처

### 2. 데이터 라벨링 검수 (미완)
- [ ] Step 3 검수 UI 실행하여 550개 라벨 검수
- [ ] 검수 완료 후 reviewed=yes 비율 확인

### 3. 파인튜닝 데이터 변환 (미완)
- [ ] Step 4 JSONL 변환 실행
- [ ] train.jsonl / validation.jsonl 생성 확인

### 4. 파인튜닝 실행 (미완, 선택)
- [ ] OpenAI Fine-tuning API 실행
- [ ] 파인튜닝 모델 vs 기본 모델 비교

### 5. 데모 자료 (미완)
- [ ] Gradio UI 스크린샷
- [ ] 감정 분석 결과 화면 캡처
- [ ] 대화 흐름 예시 캡처 (2~3턴)

---

## 남은 작업 우선순위

| 순위 | 작업 | 예상 시간 | 비고 |
|---|---|---|---|
| 1 | **데모 동작 테스트** | 30분 | python -m app.main 실행, 음성 테스트 |
| 2 | **데모 스크린샷 캡처** | 10분 | 동작 확인 후 화면 캡처 |
| 3 | **라벨링 검수** | 1~2시간 | 550개 중 일부라도 검수 |
| 4 | **JSONL 변환** | 5분 | Step 4 실행 |
| 5 | **파인튜닝** (선택) | 1시간 | OpenAI API 실행 + 대기 |

---

## 기술 스택 요약

| 기술 | 모델/버전 | 용도 |
|---|---|---|
| Python | 3.10+ | 전체 개발 |
| OpenAI Whisper | whisper-1 | STT (음성→텍스트) |
| OpenAI GPT-4o | gpt-4o | 감정/의도 분석 + 응답 생성 |
| OpenAI GPT-4o-mini | gpt-4o-mini | 안전 필터 + 자동 라벨링 |
| OpenAI TTS | tts-1 | TTS (텍스트→음성) |
| Gradio | 4.0+ | 웹 데모 UI + 검수 UI |
| AI Hub | 아동 음성 데이터 | 라벨링 원천 데이터 (2,343건) |

---

## 핵심 산출물

| 산출물 | 경로 | 설명 |
|---|---|---|
| 메인 데모 | `python -m app.main` | http://localhost:7860 |
| 검수 UI | `python data/step3_review_ui.py` | http://localhost:7861 |
| 라벨링 데이터 | `data/labeled/auto_labeled.csv` | 550건 감정/의도 라벨 |
| 대화 로그 | `logs/*.json` | 구조화된 대화 기록 |
| 포트폴리오 문서 | `PORTFOLIO.md` | 프로젝트 설명 문서 |
| 기술 가이드 | `GUIDE.md` | 아키텍처 및 코드 설명 |
