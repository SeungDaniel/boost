# 📦 **Codex 통합 개발 지시서 (Master Development Spec)**

*(그대로 복붙 가능)*

---

# 📌 Project: **Personal AI Secretary – Telegram + GPT + Notion Integration**

## 📌 Goal

사용자가 텔레그램에 자연스럽게 텍스트/음성/링크/사진 등을 보내기만 하면,

AI가 자동으로 **할 일(TODO), 아이디어(IDEA), 자료(RESOURCE), 학습(STUDY), 회고(REFLECTION)**로 분류하여 Notion DB에 저장하고,

아침/오후/저녁에 자동으로 요약/리포트를 생성하며,

필요 시 버튼 기반 명령 UI를 제공하는 개인 AI 비서 시스템을 개발한다.

---

# 🚀 **1. Core Principles (핵심 설계 원칙)**

1. **자연 입력 우선**
   * 사용자는 명령어를 외우지 않아도 된다.
   * 일반 텍스트/음성 메시지 → 자동 분류.
2. **프로젝트 중심 구조**
   * 모든 TODO/IDEA/RESOURCE/REFLECTION/STUDY는 특정 프로젝트에 연결된다.
   * 프로젝트가 없으면 자동 생성 또는 제안.
3. **자동 분류 + 자동 정리**
   * GPT가 텍스트 분석 → 카테고리/기한/중요도/프로젝트 자동 감지.
4. **정기 리포트 기반 UX**
   * 아침/오후/저녁 리포트 3회.
   * 사용자의 흐름을 방해하지 않는 방식으로 요약 제공.
5. **노션을 메인 데이터 저장소로 사용**
   * Notion DB 구조는 관계형 기반으로 통합 관리.
6. **버튼 기반 명령어 UI 제공**
   * Inline Keyboard 메뉴 제공
   * 명령어를 외워야 하는 스트레스 제거

---

# 🧭 **2. System Flow Overview**

<pre class="overflow-visible!" data-start="1301" data-end="1718"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span>[Telegram Input]</span><span>
    ↓ (Webhook)
</span><span>[FastAPI/Flask Backend]</span><span>
    ↓
</span><span>[Message Preprocessing]</span><span>
    ↓
</span><span>[Whisper STT (음성)]</span><span>
    ↓
</span><span>[GPT Classification Engine]</span><span>
    - Category Detection
    - Project Linking
    - Task Deadline/Priority Extraction
    - Summarization
    ↓
</span><span>[Notion API Integration]</span><span>
    ↓
</span><span>[Scheduler (APScheduler)]</span><span>
    ↓
</span><span>[Telegram Push Messages]</span><span>
    - Morning </span><span>Summary</span><span>
    - Afternoon Check
    - Night Report
</span></span></code></div></div></pre>

---

# 🗂 **3. Required Features (기능 요구사항)**

## ✔ A. 입력 처리 기능(Input Handler)

### 1) 수신 가능한 입력 종류

* 일반 텍스트 메시지
* 음성 메시지 (Whisper STT)
* 이미지/스크린샷
* 동영상 링크 (유튜브, 인스타 등)
* 어떤 메시지든 자연어 그대로

### 2) 버튼 기반 명령

Inline Keyboard 버튼 목록:

* 📝 Add To-do
* 💡 Add Idea
* 📂 View Projects
* ⏰ Today’s Tasks
* 📰 Daily Summary
* 🔍 Search Notes
* 🔄 Continue Last Work
* ⭐ Save Resource

### 3) Slash 명령어 (선택적)

* /todo
* /idea
* /resource
* /review
* /project
* /summary

---

## ✔ B. 자동 분류 엔진 (Classification Engine)

메시지를 받으면 GPT 모델에 아래 프롬프트 구조로 전달하여 분류:

### Categories:

1. **TODO**
2. **IDEA**
3. **RESOURCE**
4. **REFLECTION**
5. **STUDY**

### Extraction Rules:

* Project Name
* Deadline (if exists)
* Priority (High / Medium / Low)
* Context Summary (자동 요약)
* Tags 생성
* Resource 출처 (instagram/youtube/blog)

### Example Output JSON:

<pre class="overflow-visible!" data-start="2591" data-end="2792"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-json"><span><span>{</span><span>
  </span><span>"category"</span><span>:</span><span></span><span>"todo"</span><span>,</span><span>
  </span><span>"project"</span><span>:</span><span></span><span>"WildOrchard"</span><span>,</span><span>
  </span><span>"title"</span><span>:</span><span></span><span>"PT 제출 준비"</span><span>,</span><span>
  </span><span>"deadline"</span><span>:</span><span></span><span>"2025-11-28"</span><span>,</span><span>
  </span><span>"priority"</span><span>:</span><span></span><span>"high"</span><span>,</span><span>
  </span><span>"summary"</span><span>:</span><span></span><span>"발표 자료 점검 필요"</span><span>,</span><span>
  </span><span>"tags"</span><span>:</span><span></span><span>[</span><span>"school"</span><span>,</span><span></span><span>"assignment"</span><span>]</span><span>
</span><span>}</span><span>
</span></span></code></div></div></pre>

---

## ✔ C. Notion Integration Layer

### Notion DB 구조 (필수)

#### 1) **Projects DB**

* Name (title)
* Category (select)
* Description (rich_text)
* Related Tasks (relation)
* Related Ideas (relation)
* Related Resources (relation)

#### 2) **Tasks DB**

* Task (title)
* Project (relation)
* Deadline (date)
* Priority (select)
* Status(select: Today/Week/Later/Done)
* Summary(rich_text)

#### 3) **Ideas DB**

* Idea(title)
* Project (relation)
* Tags (multi_select)
* Notes (rich_text)

#### 4) **Resources DB**

* Title
* Link
* Platform(select)
* Project(relation)

#### 5) **Reflection DB**

* Date (date)
* Entry (rich_text)
* Emotion(select)
* Summary (rich_text)

---

## ✔ D. 알림·리포트 스케줄러 (Scheduler)

APScheduler 사용.

### 1) Morning Summary (09:00)

* 오늘 할 일 TOP 3
* 오늘 예정된 일정
* 어제 아이디어 1~2개

### 2) Afternoon Check (15:00)

* 오늘 진행률 점검
* 미뤄야 할 작업
* 프로젝트 진행 추천

### 3) Night Report (22:00–23:30)

* 오늘 수집된 기록 자동 요약
* 오늘 아이디어 정리
* 내일 우선순위 3개 추천
* 감정/회고 자동 생성

---

## ✔ E. “시간 남을 때” 추천 엔진

Trigger words:

* “시간 남네”
* “뭐 할까?”
* “추천해줘”
* “이어하기”

AI provides:

* 밀린 TODO 상위 3개
* 최근 아이디어 3개
* 특정 프로젝트에서 해야 할 다음 액션

---

## ✔ F. 검색 기능 (Optional but recommended)

* “OO 관련 아이디어 찾아줘”
* “10월에 저장한 거 뭐 있어?”
* “WildOrchard 자료 모아줘”

—

# 🧱 **4. Architecture Requirements**

## Backend

* Python 3.10+
* FastAPI 또는 Flask
* Webhook URL exposed via HTTPS (Oracle Cloud)
* Nginx reverse proxy (optional but recommended)

## AI Models

* OpenAI GPT-4o 또는 GPT-5
* OpenAI Whisper STT

## Data

* Notion API integration
* Local cache(optional)

## Scheduler

* APScheduler

## Deployment

* Dockerfile + docker-compose.yml (권장)
* Systemd service (옵션)

---

# 📁 **5. Suggested Folder Structure**

<pre class="overflow-visible!" data-start="4495" data-end="4829"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span>project/
│── app.py
│── config.py
│── requirements.txt
│── Dockerfile
│── docker-compose.yml
│
├── core/
│   ├── classifier.py
│   ├── stt.py
│   ├── notion.py
│   ├── scheduler.py
│   ├── prompts.py
│
├── routes/
│   ├── telegram_webhook.py
│
├── utils/
│   ├── logger.py
│   ├── parsers.py
│   ├── extractors.py
│
└── tests/
</span></span></code></div></div></pre>

---

# 💬 **6. GPT Classification Prompt (Codex가 구현해야 할 핵심)**

<pre class="overflow-visible!" data-start="4894" data-end="5168"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-text"><span><span>You are a classification AI.

Input: User message.

Task:
1. Determine category: todo, idea, resource, reflection, study.
2. Detect related project name.
3. Extract deadline (if any).
4. Estimate priority.
5. Generate a short summary.
6. Output strictly in JSON.
</span></span></code></div></div></pre>

---

# 🧪 **7. Basic Example Webhook Handler (의사코드)**

<pre class="overflow-visible!" data-start="5225" data-end="5518"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-python"><span><span>@app.post("/webhook"</span><span>)
</span><span>def</span><span></span><span>receive_message</span><span>():
    data = request.json
    text, audio, image, link = preprocess(data)
    message = resolve_text(text, audio)

    gpt_output = classify(message)
    notion.save(gpt_output)
    reply_with_buttons()

    </span><span>return</span><span> jsonify({</span><span>"ok"</span><span>: </span><span>True</span><span>})
</span></span></code></div></div></pre>

---

# 🧩 **8. MVP 우선 개발 순서**

### 1단계 (필수)

* 텔레그램 봇 → Webhook 연결
* 단일 텍스트 입력 → GPT 분류 → Notion 저장

### 2단계

* 음성(STT) 처리
* Inline 버튼 구현

### 3단계

* 아침/오후/저녁 리포트 구현

### 4단계

* 이미지/링크 → Resource DB 자동 처리

### 5단계

* "시간 남네" UX 추천 엔진

---

# 🏁 **9. Codex에게 기대하는 결과**

Codex는 위 내용 기반으로:

* 백엔드 초기 코드 생성
* Notion API 연결 코드 작성
* GPT 분류 프롬프트 구현
* Webhook 처리 로직
* Inline Keyboard UI 생성
* Scheduler 구현
* Dockerfile 작성
* 환경변수 템플릿 생성

까지 수행하면 됨.




# 📄 **codex.md — Personal AI Secretary (Telegram + GPT + Notion)**

*Master Development Spec*

---

## 📌 Overview

This project builds a **personal AI secretary** that captures all user inputs from Telegram (text, voice, images, links), automatically classifies them using GPT, saves structured data into Notion, and generates scheduled summaries (morning/afternoon/night).

User interaction is simple:  **just send messages to Telegram** .

The system handles: classification → storage → reminders → project-based organization → suggestions.

---

# 1. Core Principles

1. **Natural Input First**
   * User does **not** need to remember commands.
   * All free-form messages should be handled automatically.
2. **Project-Centric Structure**
   * Every piece of data links to a project.
   * Projects auto-created if missing.
3. **Automatic Classification**
   * Categories: `todo`, `idea`, `resource`, `study`, `reflection`.
4. **Notion as Source of Truth**
   * All structured data stored in Notion databases.
5. **Scheduled Reports**
   * Morning summary
   * Afternoon checkpoint
   * Night report (reflection + next steps)
6. **Command Buttons (Inline Keyboard)**
   * User should be able to trigger functions without memorizing commands.

---

# 2. High-Level Architecture

<pre class="overflow-visible!" data-start="1424" data-end="1651"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span>Telegram → Webhook → Backend (FastAPI/Flask)
         → Whisper STT (if audio)
         → GPT Classification Engine
         → Notion Integration Layer
         → Scheduler (APScheduler)
         → Telegram Push Reports
</span></span></code></div></div></pre>

---

# 3. Data Flow

1. Receive message via Telegram Webhook
2. Preprocess (extract text/audio/link/image)
3. STT if voice
4. GPT Classification
5. Extract:
   * category
   * project
   * deadline
   * priority
   * summary
   * tags
6. Save to Notion
7. Optional: respond with inline action buttons
8. Scheduler sends daily summaries

---

# 4. Classification Categories

| Category       | Description                            |
| -------------- | -------------------------------------- |
| `todo`       | Action items with deadlines/priorities |
| `idea`       | Creative ideas linked to a project     |
| `resource`   | Links, references, captures            |
| `study`      | School/work learning materials         |
| `reflection` | Thoughts, insights, emotional logs     |

---

# 5. Notion Database Schema

## 5.1 Projects DB

| Field             | Type      |
| ----------------- | --------- |
| Name              | title     |
| Category          | select    |
| Description       | rich_text |
| Related Tasks     | relation  |
| Related Ideas     | relation  |
| Related Resources | relation  |

---

## 5.2 Tasks DB

| Field    | Type                           |
| -------- | ------------------------------ |
| Task     | title                          |
| Project  | relation                       |
| Deadline | date                           |
| Priority | select (High/Medium/Low)       |
| Status   | select (Today/Week/Later/Done) |
| Summary  | rich_text                      |

---

## 5.3 Ideas DB

| Field   | Type         |
| ------- | ------------ |
| Idea    | title        |
| Project | relation     |
| Tags    | multi_select |
| Notes   | rich_text    |

---

## 5.4 Resources DB

| Field    | Type     |
| -------- | -------- |
| Title    | title    |
| Link     | url      |
| Platform | select   |
| Project  | relation |

---

## 5.5 Reflection DB

| Field   | Type      |
| ------- | --------- |
| Date    | date      |
| Entry   | rich_text |
| Emotion | select    |
| Summary | rich_text |

---

# 6. GPT Classification Prompt

<pre class="overflow-visible!" data-start="3277" data-end="3802"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span>You are a classification AI.

Input: User</span><span>'</span><span>s Telegram message.

Tasks:
</span><span>1.</span><span> Determine category: todo, idea, resource, study, reflection.
</span><span>2.</span><span> Detect </span><span>or</span><span> infer project name.
</span><span>3.</span><span></span><span>Extract deadline</span><span></span><span>(if</span><span> exists).
4. Estimate </span><span>priority</span><span></span><span>(high/medium/low)</span><span>.
5. Create a </span><span>short</span><span> summary.
6. Identify tags.
7. Output strictly in JSON.

Example JSON:
{
  </span><span>"category"</span><span>: </span><span>"todo"</span><span>,
  </span><span>"project"</span><span>: </span><span>"WildOrchard"</span><span>,
  </span><span>"title"</span><span>: </span><span>"PT 제출 준비"</span><span>,
  </span><span>"deadline"</span><span>: </span><span>"2025-11-28"</span><span>,
  </span><span>"priority"</span><span>: </span><span>"high"</span><span>,
  </span><span>"summary"</span><span>: </span><span>"발표 자료 점검 필요"</span><span>,
  </span><span>"tags"</span><span>: [</span><span>"school"</span><span>, </span><span>"assignment"</span><span>]
}
</span></span></code></div></div></pre>

---

# 7. Telegram Interaction Model

## 7.1 Supported Input Types

* Text
* Voice (Whisper STT)
* Images
* Links
* Videos

## 7.2 Inline Keyboard Menu

Buttons (always available after /start):

* 📝 Add To-do
* 💡 Add Idea
* 📂 View Projects
* ⏰ Today’s Tasks
* 📰 Daily Summary
* 🔍 Search Notes
* 🔄 Continue Last Work
* ⭐ Save Resource

---

# 8. Scheduler Events (APScheduler)

## Morning Summary (09:00)

* Today’s top 3 tasks
* Today’s scheduled events
* Yesterday’s key ideas

## Afternoon Checkpoint (15:00)

* Progress check
* Items to postpone
* Project recommendations

## Night Report (22:00–23:30)

* Daily reflection summary
* Important ideas collected
* Tomorrow’s top priorities
* Emotional analysis

---

# 9. Backend Requirements

* Python 3.10+
* FastAPI or Flask
* Notion SDK
* OpenAI GPT API
* OpenAI Whisper API
* APScheduler
* Docker & docker-compose (recommended)
* Oracle Cloud (deployment target)

---

# 10. Folder Structure

<pre class="overflow-visible!" data-start="4812" data-end="5146"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span>project/
│── app.py
│── config.py
│── requirements.txt
│── Dockerfile
│── docker-compose.yml
│
├── core/
│   ├── classifier.py
│   ├── stt.py
│   ├── notion.py
│   ├── scheduler.py
│   ├── prompts.py
│
├── routes/
│   ├── telegram_webhook.py
│
├── utils/
│   ├── extractors.py
│   ├── parsers.py
│   ├── logger.py
│
└── tests/
</span></span></code></div></div></pre>

---

# 11. Pseudocode — Webhook Handler

<pre class="overflow-visible!" data-start="5189" data-end="5460"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre! language-python"><span><span>@app.post("/webhook"</span><span>)
</span><span>def</span><span></span><span>webhook</span><span>():
    data = request.json
    msg = preprocess_input(data)

    text = convert_audio_if_needed(msg)
    classified = gpt_classify(text)

    notion.save(classified)
    send_inline_buttons(chat_id)

    </span><span>return</span><span> {</span><span>"ok"</span><span>: </span><span>True</span><span>}
</span></span></code></div></div></pre>

---

# 12. MVP Development Roadmap

## Phase 1 — Core Pipeline

* Telegram → Webhook
* Text → GPT → Notion 저장

## Phase 2 — STT & Buttons

* Whisper STT 처리
* Inline keyboard 구현

## Phase 3 — Scheduler

* Morning / Afternoon / Night summary

## Phase 4 — Resource Handling

* 링크/이미지 자동 분류

## Phase 5 — “시간 남네” 추천 엔진

* Natural-language triggers
* Next-action recommendations

---

# 13. Deliverables Expected from Codex

Codex should generate:

* Backend boilerplate
* Telegram webhook route
* Notion API wrapper
* GPT classification logic
* STT integration
* Scheduler tasks
* Inline keyboard UI
* Docker deployment configs
