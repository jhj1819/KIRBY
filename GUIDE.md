# KIRBY 프로젝트 기술 가이드

> 이 문서는 KIRBY 프로토타입의 기술 스택, 프로젝트 구조, 아키텍처,
> 그리고 데이터 라벨링 파이프라인까지 전체를 쉽게 설명합니다.

---

## 1. KIRBY가 뭐야?

KIRBY는 **AI 유아 케어 인형**이야.
아이가 말을 하면, KIRBY가 그 말을 듣고 → 감정을 파악하고 → 따뜻하게 대답해줘.

예시:
```
아이: "엄마가 안 와... 보고 싶어"
  ↓
KIRBY가 듣고 (STT)
  ↓
감정 분석: 슬픔, 강도 4/5, 의도: 가족_이야기
  ↓
KIRBY: "엄마가 보고 싶구나. 엄마도 빨리 오고 싶어할 거야. KIRBY가 같이 있어줄게!"
  ↓
음성으로 들려줌 (TTS)
```

---

## 2. 기술 스택 (사용한 기술들)

### 한눈에 보기

```
┌───────────────────────────────────────────────────────┐
│                     KIRBY 기술 스택                     │
├──────────────┬────────────────────────────────────────┤
│ 언어          │ Python 3.10+                           │
│ AI 엔진       │ OpenAI API (GPT-4o, Whisper, TTS)      │
│ 자동 라벨링   │ OpenAI GPT-4o-mini                      │
│ 웹 UI        │ Gradio                                  │
│ 데이터 출처   │ AI Hub 아동 음성 데이터                   │
│ 환경변수      │ python-dotenv                            │
└──────────────┴────────────────────────────────────────┘
```

### 각 기술이 하는 일

#### (1) Python
- 프로젝트 전체를 파이썬으로 작성했어
- 버전 3.10 이상 필요

#### (2) OpenAI API — 4가지 역할

| API | 모델 | 역할 | 사용 위치 |
|---|---|---|---|
| **Whisper** | whisper-1 | 음성 → 텍스트 변환 (STT) | `app/stt.py` |
| **GPT-4o** | gpt-4o | 감정 분석 + 의도 파악 + 답변 생성 | `app/llm.py` |
| **GPT-4o-mini** | gpt-4o-mini | 안전 필터 + 자동 라벨링 | `app/safety_filter.py`, `data/step2_auto_label.py` |
| **TTS** | tts-1 | 텍스트 → 음성 변환 | `app/tts.py` |

하나의 API 키(`OPENAI_API_KEY`)로 네 가지를 모두 사용해.

#### (3) Gradio
- 웹 브라우저에서 마이크 녹음 → 결과 확인할 수 있는 UI를 만들어주는 라이브러리
- KIRBY 메인 데모 UI (`app/main.py`) → `http://localhost:7860`
- 라벨링 검수 UI (`data/step3_review_ui.py`) → `http://localhost:7861`
- 별도의 HTML/CSS/JavaScript 없이 파이썬 코드만으로 UI 생성

#### (4) python-dotenv
- `.env` 파일에 적어둔 API 키를 파이썬에서 읽어오는 라이브러리
- 코드에 API 키를 직접 적지 않아도 되니까 보안에 좋음

#### (5) AI Hub 아동 음성 데이터
- 출처: AI Hub (국가 AI 데이터셋)
- 내용: 아동(7~9세)의 자유 발화 녹음 + 전사 텍스트
- 형식: JSON (화자 정보 + 환경 + 전사 텍스트 포함)
- 용도: 감정/의도 라벨링의 원천 데이터로 사용

---

## 3. 프로젝트 폴더 구조

```
kirby-ai-prototype/
│
├── app/                          ← 핵심 코드 (실제 동작하는 부분)
│   ├── __init__.py               ← 패키지 표시 파일 (빈 파일)
│   ├── main.py                   ← 프로그램 시작점 (Gradio UI)
│   ├── pipeline.py               ← 전체 흐름을 연결하는 컨트롤러
│   ├── stt.py                    ← 음성 → 텍스트 (귀)
│   ├── llm.py                    ← 감정분석 + 응답생성 (두뇌)
│   ├── tts.py                    ← 텍스트 → 음성 (입)
│   ├── safety_filter.py          ← 유아 안전 필터 (보호막)
│   └── conversation_logger.py    ← 대화 기록 저장 (일기장)
│
├── config/                       ← 설정 파일 (동작 규칙 정의)
│   ├── __init__.py
│   ├── emotions.py               ← 7가지 감정 정의
│   ├── intents.py                ← 15가지 의도 정의
│   └── prompts.py                ← GPT에게 보내는 지시문
│
├── data/                         ← 데이터 라벨링 파이프라인
│   ├── step1_parse_aihub.py      ← AI Hub JSON → CSV 텍스트 추출
│   ├── step2_auto_label.py       ← GPT로 감정/의도 자동 라벨링
│   ├── step3_review_ui.py        ← 라벨링 검수 UI (브라우저)
│   ├── step4_convert_jsonl.py    ← 파인튜닝용 JSONL 변환
│   ├── raw/                      ← Step 1 결과 (추출된 텍스트)
│   │   └── parsed_aihub.csv
│   ├── labeled/                  ← Step 2 결과 (라벨링된 데이터)
│   │   └── auto_labeled.csv
│   └── finetuning/               ← Step 4 결과 (학습용 파일)
│       ├── train.jsonl
│       └── validation.jsonl
│
├── logs/                         ← 대화 로그 저장 폴더
├── outputs/                      ← TTS 음성 파일 임시 저장
│
├── .env                          ← API 키 (비공개, Git 제외)
├── .env.example                  ← API 키 템플릿 (공개용)
├── .gitignore                    ← Git에서 제외할 파일 목록
├── requirements.txt              ← 필요한 패키지 목록
├── GUIDE.md                      ← 이 파일 (기술 가이드)
└── README.md                     ← 프로젝트 소개
```

### 폴더별 역할 요약

| 폴더 | 역할 | 비유 |
|---|---|---|
| `app/` | 실제 동작하는 코드 | KIRBY의 몸 |
| `config/` | 감정, 의도, 프롬프트 정의 | KIRBY의 성격과 규칙 |
| `data/` | 데이터 라벨링 파이프라인 | KIRBY의 학습 준비실 |
| `logs/` | 대화 기록 자동 저장 | KIRBY의 일기장 |
| `outputs/` | 생성된 음성 파일 임시 보관 | KIRBY의 녹음기 |

---

## 4. 아키텍처 — Part A: 메인 파이프라인

KIRBY의 핵심은 **5단계 파이프라인**이야.
아이가 말하면, 이 5단계를 순서대로 거쳐서 응답이 나와.

```
[아이의 음성]
     │
     ▼
┌──────────────────────────────────────────────┐
│  Step 1: STT (stt.py)                        │
│  ┌────────────────────────────────────────┐  │
│  │ OpenAI Whisper API                     │  │
│  │ - 음성 파일 → 텍스트로 변환            │  │
│  │ - 언어 자동 감지 (ko/en/ja/zh)         │  │
│  │ - 출력: {"text": "...", "language": "ko"} │
│  └────────────────────────────────────────┘  │
│  예시: 아이 음성 → "엄마 보고 싶어"           │
└──────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────┐
│  Step 2: LLM 분석 + 응답 (llm.py)            │
│  ┌────────────────────────────────────────┐  │
│  │ OpenAI GPT-4o API                      │  │
│  │ - 감정 분류 (7종): 슬픔               │  │
│  │ - 감정 강도 (1~5): 4                  │  │
│  │ - 의도 인식 (15종): 가족_이야기        │  │
│  │ - 유아 맞춤 응답 생성                  │  │
│  └────────────────────────────────────────┘  │
│  예시: "엄마가 보고 싶구나. 엄마도 금방 올 거야!" │
└──────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────┐
│  Step 3: Safety Filter (safety_filter.py)    │
│  ┌────────────────────┐  ┌────────────────┐  │
│  │ 1차: 키워드 필터   │→│ 2차: LLM 필터  │  │
│  │ "죽","kill" 등     │  │ GPT-4o-mini로  │  │
│  │ 20개 위험 키워드   │  │ 의미 분석      │  │
│  │ (비용 0, 즉시)    │  │ (SAFE/UNSAFE)  │  │
│  └────────────────────┘  └────────────────┘  │
│  위험하면 → 안전한 대체 응답으로 교체          │
└──────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────┐
│  Step 4: TTS (tts.py)                        │
│  ┌────────────────────────────────────────┐  │
│  │ OpenAI TTS API (tts-1 모델)            │  │
│  │ - 텍스트 → 음성 파일(.mp3) 생성        │  │
│  │ - 음성: nova (따뜻한 여성 음성)         │  │
│  │ - 속도: 0.95배 (유아 대상 약간 느리게)  │  │
│  └────────────────────────────────────────┘  │
│  출력: outputs/kirby_response_xxxxx.mp3      │
└──────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────┐
│  Step 5: 대화 로깅 (conversation_logger.py)  │
│  - 대화 내용을 JSON으로 logs/에 자동 저장     │
│  - 감정, 의도, 안전필터 결과 등 전부 기록     │
│  - 향후 모델 학습 데이터로 활용 가능          │
└──────────────────────────────────────────────┘
     │
     ▼
[아이에게 음성 응답 재생]
```

### 모듈 간 관계도

누가 누구를 호출하는지 보여주는 그림:

```
사용자 (브라우저)
     │
     ▼
┌─────────────┐      ┌──────────────────┐
│  main.py    │─────→│  config/         │
│  (Gradio UI)│      │  emotions.py     │
│             │      │  intents.py      │
└──────┬──────┘      │  prompts.py      │
       │              └──────────────────┘
       ▼                      ▲
┌─────────────┐               │
│ pipeline.py │───────────────┘
│ (컨트롤러)  │
└──┬──┬──┬──┬─┘
   │  │  │  │
   │  │  │  └──→ conversation_logger.py → logs/*.json
   │  │  │
   │  │  └─────→ tts.py ─────→ OpenAI TTS API → outputs/*.mp3
   │  │
   │  └────────→ safety_filter.py ──→ OpenAI GPT-4o-mini API
   │
   └───────────→ stt.py ─────→ OpenAI Whisper API
                 llm.py ─────→ OpenAI GPT-4o API
```

### 각 파일의 역할 상세

#### `main.py` — 프로그램 시작점

```
역할: Gradio 웹 UI + 사용자 입출력 처리
비유: KIRBY의 "얼굴" (사용자가 보는 화면)

하는 일:
1. .env에서 API 키 로드
2. API 키 없으면 에러 메시지 출력 후 종료
3. Gradio UI 구성 (마이크, 버튼, 결과 표시)
4. 사용자가 녹음하면 → pipeline.process() 호출
5. 결과를 화면에 표시 (감정, 응답 텍스트, 음성)
```

#### `pipeline.py` — 전체 흐름 컨트롤러

```
역할: STT → LLM → Safety → TTS → 로깅 순서 제어
비유: KIRBY의 "신경계" (각 기관을 연결)

하는 일:
1. stt.py 호출 → 음성을 텍스트로 변환
2. llm.py 호출 → 감정 분석 + 응답 생성
3. safety_filter.py 호출 → 응답 안전성 검증
4. tts.py 호출 → 응답을 음성으로 변환
5. conversation_logger로 기록
6. 대화 히스토리 관리 (최근 6턴 유지)
```

#### `stt.py` — 음성 인식 (Whisper)

```
역할: 아이의 음성을 텍스트로 변환
비유: KIRBY의 "귀"
API: OpenAI Whisper (whisper-1 모델)

입력: 음성 파일 경로 (.wav, .mp3 등)
출력: {"text": "엄마 보고 싶어", "language": "ko"}

특징: 언어를 자동으로 감지함 (한/영/일/중)

코드 핵심 (stt.py):
  client.audio.transcriptions.create(
      model="whisper-1",
      file=audio_file,
      response_format="verbose_json"  ← 언어 감지 정보 포함
  )
```

#### `llm.py` — 감정 분석 + 응답 생성 (GPT-4o)

```
역할: 텍스트를 분석하여 감정/의도 파악 + 아이에게 할 답변 생성
비유: KIRBY의 "두뇌"
API: OpenAI GPT-4o

입력: "엄마 보고 싶어" + 이전 대화 기록
출력: {
    "emotion": "슬픔",
    "intensity": 4,
    "intent": "가족_이야기",
    "response": "엄마가 보고 싶구나...",
    "detected_language": "ko",
    "emotion_summary": "엄마를 그리워하는 슬픈 감정"
}

핵심: system prompt(config/prompts.py)로 GPT에게
      "너는 유아 케어 인형이야, 이 형식으로 대답해"라고 지시

코드 핵심 (llm.py):
  response_format={"type": "json_object"}  ← JSON으로만 응답하도록 강제
  conversation_history[-6:]                ← 최근 6턴만 유지 (토큰 절약)
```

#### `tts.py` — 텍스트 → 음성 변환 (OpenAI TTS)

```
역할: KIRBY의 답변 텍스트를 음성 파일로 변환
비유: KIRBY의 "입"
API: OpenAI TTS (tts-1 모델)

입력: "엄마가 보고 싶구나. 엄마도 금방 올 거야!"
출력: outputs/kirby_response_abc12345.mp3

코드 핵심 (tts.py):
  client.audio.speech.create(
      model="tts-1",
      voice="nova",   ← 따뜻한 여성 음성 (유아 친화적)
      input=text,
      speed=0.95       ← 약간 느리게 (유아 대상)
  )
```

#### `safety_filter.py` — 안전 필터

```
역할: GPT가 생성한 응답이 아이에게 안전한지 검증
비유: KIRBY의 "보호막"

2단계 구조:

  1단계: 키워드 필터 (빠르고 무료)
  ┌─────────────────────────────────────┐
  │ 응답에 "죽", "kill", "死" 등       │
  │ 20개 위험 키워드가 포함되어 있나?   │
  │ → 있으면 즉시 차단                  │
  │ → 없으면 2단계로                    │
  └─────────────────────────────────────┘

  2단계: LLM 필터 (정확하지만 비용 발생)
  ┌─────────────────────────────────────┐
  │ GPT-4o-mini에게 물어봄:             │
  │ "이 응답이 3~7세 아이에게 안전해?"  │
  │ → SAFE → 통과                       │
  │ → UNSAFE → 안전한 대체 응답으로 교체 │
  └─────────────────────────────────────┘

대체 응답 예시 (4개 언어):
  ko: "음, 그 이야기는 나중에 엄마아빠랑 같이 하면 어떨까?"
  en: "Hmm, how about we talk about something fun instead?"
  ja: "うーん、別の楽しい話をしようか？"
  zh: "嗯，我们聊点有趣的事情吧？"
```

#### `conversation_logger.py` — 대화 기록

```
역할: 모든 대화를 구조화된 JSON으로 저장
비유: KIRBY의 "일기장"

저장 위치: logs/SESSION_날짜_시간_랜덤.json

기록 내용 (제안서 라벨링 스키마):
- conversation_id: 세션 ID
- scenario: 대화 시나리오 (의도)
- mode: 대화 방식 (1:1)
- emotion: 감정
- emotion_intensity: 강도
- intent: 의도
- user_text: 아이가 한 말
- kirby_response: KIRBY 답변
- safety_status: 안전 필터 결과
- timestamp: 시각

활용: 향후 모델 학습 데이터로 사용 가능
```

### config 파일들

```
config/emotions.py
├── EMOTIONS: 7가지 감정 정의 (이름, 이모지, 색상, 설명)
│   기쁨, 슬픔, 분노, 두려움, 놀람, 혐오, 중립
├── INTENSITY_LABELS: 강도 1~5 한글 라벨
│   1: 아주 약함, 2: 약함, 3: 보통, 4: 강함, 5: 매우 강함
└── SUPPORTED_LANGUAGES: 지원 언어 4개
    ko: 한국어, en: English, ja: 日本語, zh: 中文

config/intents.py
└── INTENTS: 15가지 의도 정의
    놀이_요청, 이야기_요청, 질문, 감정_표현, 인사,
    식사_관련, 수면_관련, 가족_이야기, 친구_이야기, 학습_요청,
    칭찬_요청, 도움_요청, 거부_표현, 신체_불편, 일상_대화

config/prompts.py
├── KIRBY_SYSTEM_PROMPT: GPT에게 보내는 메인 지시문
│   "너는 KIRBY야, 감정/의도 분석해서 JSON으로 응답해"
└── SAFETY_CHECK_PROMPT: 안전 필터용 지시문
    "이 응답이 3~7세에게 안전한지 판단해"
```

---

## 5. 아키텍처 — Part B: 데이터 라벨링 파이프라인

메인 파이프라인(Part A)과 별도로, 감정/의도 모델을 학습시키기 위한
**데이터 라벨링 파이프라인**이 `data/` 폴더에 있어.

### 전체 흐름

```
[AI Hub 아동 음성 JSON 파일들 (2,343개)]
     │
     │  Step 1: step1_parse_aihub.py
     │  AI Hub JSON에서 텍스트, 화자 정보 추출
     ▼
┌──────────────────────────────────────────────┐
│  data/raw/parsed_aihub.csv                   │
│                                              │
│  id | text                    | age | gender │
│  1  | 피아노 학원에서 부채... | 9   | F      │
│  2  | 아주 아주 재미가 있었다 | 9   | F      │
│  ...                                         │
│  2343개 행                                    │
└──────────────────────────────────────────────┘
     │
     │  Step 2: step2_auto_label.py
     │  각 텍스트를 GPT-4o-mini에게 보내서
     │  "이 문장의 감정/의도가 뭐야?" 자동 라벨링
     ▼
┌──────────────────────────────────────────────┐
│  data/labeled/auto_labeled.csv               │
│                                              │
│  id | text         | emotion | intent        │
│  1  | 피아노 학원..| 중립    | 일상_대화     │
│  2  | 아주 재미가..| 기쁨    | 감정_표현     │
│  ...                                         │
│  550개 라벨링 완료 (현재)                     │
└──────────────────────────────────────────────┘
     │
     │  Step 3: step3_review_ui.py
     │  브라우저에서 라벨 검수/수정
     │  (Label Studio 스타일 UI)
     ▼
┌──────────────────────────────────────────────┐
│  같은 CSV 파일, reviewed=yes로 업데이트       │
│                                              │
│  GPT가 "기쁨"이라고 했는데 실제로는 "중립"   │
│  → 사람이 직접 수정 → 검수 완료 표시          │
└──────────────────────────────────────────────┘
     │
     │  Step 4: step4_convert_jsonl.py
     │  검수 완료 데이터 → OpenAI 파인튜닝 형식 변환
     │  Train(80%) / Validation(20%) 분리
     ▼
┌──────────────────────────────────────────────┐
│  data/finetuning/                            │
│  ├── train.jsonl       (학습용, 440개)        │
│  └── validation.jsonl  (검증용, 110개)        │
│                                              │
│  각 줄이 하나의 학습 데이터:                  │
│  {"messages": [                              │
│    {"role": "system", "content": "시스템..."},│
│    {"role": "user", "content": "엄마 보고.."},│
│    {"role": "assistant", "content": "{...}"}  │
│  ]}                                          │
└──────────────────────────────────────────────┘
     │
     │  (향후) OpenAI Fine-tuning API
     ▼
┌──────────────────────────────────────────────┐
│  파인튜닝된 모델                              │
│  ft:gpt-4o-mini:your-org::xxxxx              │
│                                              │
│  → llm.py에서 model="ft:..." 로 교체하면 끝  │
└──────────────────────────────────────────────┘
```

### 각 Step 상세 설명

#### Step 1: `step1_parse_aihub.py` — AI Hub 데이터 파싱

```
목적: AI Hub JSON 파일에서 필요한 정보만 추출

AI Hub JSON 원본 구조 (한 파일):
{
  "Transcription": {"LabelText": "다음에는 부채 말고 다른 것을 만들면 좋겠다."},
  "Speaker": {"Age": "9", "Gender": "F", "AgeGroup": "G02"},
  "Environment": {"RecordingEnviron": "Home"},
  "File": {"FileLength": "7.168", "FileName": "K000...wav"},
  ...
}

추출하는 필드:
- text: 전사 텍스트 (아이가 실제로 말한 내용)
- age: 나이
- gender: 성별
- recording_env: 녹음 환경
- audio_length_sec: 음성 길이

실행 방법:
  python data/step1_parse_aihub.py --input_dir "AI Hub 데이터 폴더 경로"

출력: data/raw/parsed_aihub.csv
```

#### Step 2: `step2_auto_label.py` — GPT 자동 라벨링

```
목적: 텍스트에 감정/의도 라벨을 자동으로 부여

방법: 각 텍스트를 GPT-4o-mini에게 보내서 분류

프롬프트:
  "다음 아동 발화 텍스트를 분석하여 감정과 의도를 분류해주세요.
   감정 (7가지 중 택 1): 기쁨, 슬픔, 분노, 두려움, 놀람, 혐오, 중립
   의도 (15가지 중 택 1): 놀이_요청, 이야기_요청, ...
   감정 강도 (1~5): 1: 아주 약함 ~ 5: 매우 강함
   발화 텍스트: "엄마 보고 싶어"
   → {"emotion": "슬픔", "intensity": 4, "intent": "가족_이야기"}"

GPT-4o-mini를 쓰는 이유:
  - GPT-4o보다 10배 저렴 (분류 작업에는 충분)
  - 550개 라벨링 비용: 약 $0.55 (700원 정도)

실행 방법:
  python data/step2_auto_label.py --input data/raw/parsed_aihub.csv --limit 500

출력: data/labeled/auto_labeled.csv (reviewed=no 상태)
```

#### Step 3: `step3_review_ui.py` — 라벨링 검수 UI

```
목적: GPT 자동 라벨의 정확성을 사람이 확인/수정

왜 필요한가:
  GPT가 "기쁨"이라고 했지만 실제로는 "중립"일 수 있음
  자동 라벨링만으로는 학습 데이터 품질이 보장 안 됨
  → 사람이 검수해야 "직접 라벨링했다"고 말할 수 있음

UI 구성 (Label Studio / Prodigy 스타일):
  ┌─────────────────────────────────────────┐
  │ 진행률 바: ████░░░░ 120/550 (21.8%)     │
  │                                         │
  │ #120 / 550  [미검수]  화자: 7세/여       │
  │ "아파트 언니들이랑 친구랑 놀았다"        │
  │                                         │
  │ GPT 라벨: [😊 기쁨 (4/5)] [🎯 놀이_요청] │
  │                                         │
  │ 감정: ○기쁨 ●슬픔 ○분노 ○중립 ...       │ ← 수정 가능
  │ 강도: ───●──── (3/5)                    │ ← 수정 가능
  │ 의도: [친구_이야기 ▼]                    │ ← 수정 가능
  │                                         │
  │ [< 이전] [승인 >] [수정&저장 >] [건너뛰기]│
  └─────────────────────────────────────────┘

  오른쪽 사이드바:
  - 번호로 이동, 미검수 항목 점프
  - 감정별 필터
  - 실시간 감정/의도 분포 통계 차트

실행 방법:
  python data/step3_review_ui.py
  → http://localhost:7861 에서 열림

검수 작업 흐름:
  1. 텍스트와 GPT 라벨을 확인
  2. 맞으면 → "승인" 클릭 (그대로 저장)
  3. 틀리면 → 감정/의도/강도 수정 후 "수정&저장" 클릭
  4. 수정된 데이터는 CSV에 reviewed=yes로 자동 저장
```

#### Step 4: `step4_convert_jsonl.py` — 파인튜닝 데이터 변환

```
목적: 검수 완료 데이터를 OpenAI 파인튜닝 형식으로 변환

변환 형식:
  CSV 한 행:
    text="엄마 보고 싶어", emotion="슬픔", intensity=4, intent="가족_이야기"

  → JSONL 한 줄:
    {"messages": [
      {"role": "system", "content": "당신은 KIRBY라는..."},
      {"role": "user", "content": "엄마 보고 싶어"},
      {"role": "assistant", "content": "{\"emotion\":\"슬픔\",...}"}
    ]}

Train/Validation 분리:
  - 전체의 80% → train.jsonl (학습용)
  - 전체의 20% → validation.jsonl (검증용)
  - 셔플 후 분리 (seed=42로 재현 가능)

실행 방법:
  python data/step4_convert_jsonl.py

출력:
  data/finetuning/train.jsonl
  data/finetuning/validation.jsonl

파인튜닝 실행 (향후):
  openai api fine_tuning.jobs.create \
    -t data/finetuning/train.jsonl \
    -v data/finetuning/validation.jsonl \
    -m gpt-4o-mini-2024-07-18
```

---

## 6. API 호출 흐름과 비용

### 메인 파이프라인 (대화 1턴당)

```
1. Whisper API    ×1회  → STT (음성→텍스트)
2. GPT-4o API     ×1회  → 감정분석 + 응답생성
3. GPT-4o-mini API ×1회  → 안전 필터 (2차 검증)
4. TTS API        ×1회  → 텍스트→음성

예상 비용 (1턴당):
- Whisper: ~$0.006/분
- GPT-4o: ~$0.01 (입력+출력)
- GPT-4o-mini: ~$0.001 (안전 필터)
- TTS: ~$0.015/1000자
────────────────────
합계: 약 $0.03 (약 40원) / 턴
```

### 데이터 라벨링 (자동 라벨링)

```
GPT-4o-mini API ×1회/텍스트 → 감정/의도 분류

비용:
- 100개당 약 $0.10 (약 130원)
- 550개 완료 시 약 $0.55 (약 700원)
- 2,343개 전체 시 약 $2.35 (약 3,000원)
```

---

## 7. 실행 방법 총정리

### KIRBY 메인 데모

```bash
cd kirby-ai-prototype

# 1. 패키지 설치
pip install -r requirements.txt

# 2. API 키 설정 (.env 파일에 키 입력)
cp .env.example .env

# 3. 실행
python -m app.main

# 4. 브라우저에서 접속
# http://localhost:7860
```

### 데이터 라벨링 파이프라인

```bash
# Step 1: AI Hub 데이터 파싱
python data/step1_parse_aihub.py --input_dir "AI Hub 데이터 폴더 경로"

# Step 2: GPT 자동 라벨링 (50개만 테스트)
python data/step2_auto_label.py --input data/raw/parsed_aihub.csv --limit 50

# Step 3: 라벨링 검수 UI
python data/step3_review_ui.py
# → http://localhost:7861

# Step 4: 파인튜닝용 JSONL 변환
python data/step4_convert_jsonl.py
```

---

## 8. 핵심 설계 포인트

### (1) 멀티모달 파이프라인
음성 입력 → 텍스트 처리 → 음성 출력.
하나의 모달(텍스트)만 다루는 챗봇과 달리, 3가지 모달(음성→텍스트→음성)을 연결했어.

### (2) 원콜 멀티태스킹
GPT-4o를 1번만 호출해서 감정(7종) + 의도(15종) + 응답을 동시에 처리해.
따로따로 호출하면 느리고 비싸지만, JSON 응답 형식으로 한 번에 해결.

### (3) 2단계 안전 필터
키워드 필터(빠르고 무료) + LLM 필터(정확하지만 유료)를 조합.
하이브리드 챗봇의 "환각 제어"를 멀티모달로 확장한 개념.

### (4) 멀티턴 대화
최근 6턴의 대화 히스토리를 GPT에 함께 보내서 맥락을 유지.
"아까 슬프다고 했잖아"처럼 이전 대화를 기억함.

### (5) 구조화된 로깅
제안서의 라벨링 스키마에 맞춰 대화를 기록.
나중에 자체 감정 분류 모델을 학습할 때 훈련 데이터로 활용 가능.

### (6) 데이터 라벨링 파이프라인
AI Hub 원천 데이터 → GPT 자동 라벨링 → 사람 검수 → 파인튜닝 데이터.
현업의 ML 데이터 파이프라인과 동일한 구조:
"데이터 수집 → 자동 라벨링 → 검수(Quality Assurance) → 학습 데이터 생성"

### (7) 현업 스타일 검수 도구
Label Studio / Prodigy와 같은 현업 라벨링 도구의 핵심 기능을 구현:
- 진행률 추적, 감정별 필터, 통계 대시보드, 승인/수정 분리
- 검수 결과가 즉시 CSV에 반영되어 데이터 손실 없음

---

## 9. 현재 진행 현황

| 항목 | 상태 | 비고 |
|---|---|---|
| 메인 파이프라인 | 완료 | STT → LLM → Safety → TTS |
| Gradio 데모 UI | 완료 | http://localhost:7860 |
| AI Hub 데이터 파싱 | 완료 | 2,343개 텍스트 추출 |
| GPT 자동 라벨링 | 550/2,343 | 부분 완료 (필요시 추가 가능) |
| 라벨링 검수 UI | 완료 | http://localhost:7861 |
| JSONL 변환 | 준비됨 | 검수 후 실행 |
| 파인튜닝 | 미진행 | JSONL 변환 후 진행 가능 |
