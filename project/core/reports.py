import logging
from datetime import datetime

from project.config import get_settings
from project.core.telegram import send_message
from project.core.notion import NotionClient
from project.utils.templates import format_report_message

logger = logging.getLogger(__name__)


def morning_report() -> None:
    _send_report("morning")


def afternoon_report() -> None:
    _send_report("afternoon")


def night_report() -> None:
    _send_report("night")


def _send_report(period: str) -> None:
    settings = get_settings()
    notion = NotionClient(settings.notion_api_key)
    try:
        report = notion.generate_report(period)
        message = format_report_message(period, report)
        send_message(settings.telegram_bot_token, message, chat_id=settings.telegram_default_chat_id)
        logger.info("Sent %s report", period)
    except Exception as exc:
        logger.exception("Failed to send %s report: %s", period, exc)
