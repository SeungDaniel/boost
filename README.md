
# Personal AI Secretary (FastAPI + Telegram + GPT + Notion)

codex.md 기반으로 만든 템플릿입니다. API 키/DB ID만 채우면 바로 E2E를 붙일 수 있습니다.

## 빠른 시작
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.sample .env  # 값 채우기
uvicorn project.app:app --reload --port 8000
```

## 필요한 환경 변수 (.env)
- `OPENAI_API_KEY` : GPT/Whisper 키
- `TELEGRAM_BOT_TOKEN` : 텔레그램 봇 토큰
- `TELEGRAM_WEBHOOK_SECRET` : 텔레그램 Webhook 헤더 검증용
- `TELEGRAM_DEFAULT_CHAT_ID` : 리포트 푸시용 기본 채팅 ID
- `NOTION_API_KEY` : 노션 API 키
- `NOTION_*_DB` : Projects/Tasks/Ideas/Resources/Reflections DB ID들
- `TIMEZONE` : 스케줄러 타임존 (기본 Asia/Seoul)
- `BASE_URL` : 배포 URL (Webhook 등록에 사용)

## 텔레그램 Webhook 등록 예시
```bash
export TELEGRAM_BOT_TOKEN=...
export TELEGRAM_WEBHOOK_SECRET=...
export BASE_URL=https://your-domain.com
curl -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"${BASE_URL}/telegram/webhook\", \"secret_token\": \"${TELEGRAM_WEBHOOK_SECRET}\"}"
```

## 주요 구성
- `project/app.py` : FastAPI 앱, 스케줄러 구동
- `project/routes/telegram_webhook.py` : 텔레그램 업데이트 수신 → 분류 → 노션 적재 → 응답
- `project/core/classifier.py` : GPT 분류 엔진(JSON 가드)
- `project/core/notion.py` : 노션 페이지 생성/프로젝트 업서트
- `project/core/stt.py` : Whisper STT 호출(파일 경로 입력 필요)
- `project/core/reports.py` + `core/scheduler.py` : 아침/오후/밤 리포트 스켈레톤
- `project/utils/templates.py` : 버튼/메시지 포맷

## 다음 작업(필수 채움)
- Notion DB 스키마를 codex.md에 맞게 생성 후 `.env`에 DB ID 입력.
- 텔레그램 파일 다운로드 로직(voice/file_id → 파일 저장) 추가.
- 보고서 생성 로직: 노션 데이터 쿼리 후 요약(GPT) 구현.
- 버튼 콜백 처리(Inline keyboard callback_query 라우트) 및 검색/추천 명령 처리.
- 배포 시 Nginx 리버스 프록시, HTTPS 적용.
