import logging
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request

from project.config import get_settings
from project.core.classifier import Classifier
from project.core.notion import NotionClient
from project.core.rag import RAGEngine
from project.core.telegram import send_message_async
from project.utils.parsers import extract_message
from project.utils.templates import default_reply_keyboard, format_classification_response

logger = logging.getLogger(__name__)
router = APIRouter()

classifier = Classifier()
notion = NotionClient()
rag = RAGEngine()
settings = get_settings()


@router.post("/webhook")
async def telegram_webhook(request: Request, background_tasks: BackgroundTasks):
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
    if settings.telegram_webhook_secret and secret != settings.telegram_webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    update = await request.json()
    message = extract_message(update)
    if not message or not message.get("text"):
        logger.info(f"Non-text message received: {update}")
        return {"ok": True}

    chat_id = message["chat_id"]
    text = message["text"]

    try:
        # 1. Classify
        classification = classifier.classify(text)
        category = classification.get("category", "todo")

        if category == "search":
            # Search Flow
            answer = rag.search(text)
            await send_message_async(
                settings.telegram_bot_token,
                chat_id=chat_id,
                text=f"🔍 *Search Result*:\n{answer}",
                reply_markup=default_reply_keyboard(),
            )
        else:
            # Save Flow
            # 2. Save to Notion (Background)
            background_tasks.add_task(
                notion.create_entry, 
                category, 
                classification
            )
            
            # 3. Index to RAG (Background)
            background_tasks.add_task(
                rag.add_entry,
                text,
                classification
            )

            # 4. Reply immediately
            reply_text = format_classification_response(classification)
            await send_message_async(
                settings.telegram_bot_token,
                chat_id=chat_id,
                text=f"{reply_text}\n\n_💾 Saving to Notion & Indexing..._",
                reply_markup=default_reply_keyboard(),
            )
    except Exception as exc:
        logger.exception("Failed to process message: %s", exc)
        await send_message_async(
            settings.telegram_bot_token,
            chat_id=chat_id,
            text="처리 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요.",
        )
    return {"ok": True}
