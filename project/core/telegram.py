import logging
from typing import Any, Dict, Optional

import httpx

logger = logging.getLogger(__name__)


def _api_url(token: str, method: str) -> str:
    return f"https://api.telegram.org/bot{token}/{method}"


async def send_message_async(
    token: str,
    chat_id: int,
    text: str,
    reply_markup: Optional[Dict[str, Any]] = None,
) -> None:
    url = _api_url(token, "sendMessage")
    payload: Dict[str, Any] = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()


def send_message(token: str, text: str, chat_id: Optional[int] = None) -> None:
    if chat_id is None:
        logger.warning("chat_id missing; skipping send")
        return
    try:
        httpx.post(
            _api_url(token, "sendMessage"),
            json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
            timeout=10.0,
        ).raise_for_status()
    except Exception as exc:
        logger.exception("Failed to send message: %s", exc)
