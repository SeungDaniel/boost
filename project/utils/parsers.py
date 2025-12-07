from typing import Any, Dict, Optional


def extract_message(update: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Extracts chat_id, text, and voice file_id if present.
    """
    message = update.get("message") or update.get("edited_message")
    if not message:
        return None

    chat_id = message.get("chat", {}).get("id")
    text = message.get("text")
    voice = message.get("voice")
    return {"chat_id": chat_id, "text": text, "voice": voice}
