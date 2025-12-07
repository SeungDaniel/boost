from typing import Any, Dict, List


def default_reply_keyboard() -> Dict[str, Any]:
    buttons = [
        [{"text": "📝 Add To-do", "callback_data": "add_todo"}, {"text": "💡 Add Idea", "callback_data": "add_idea"}],
        [
            {"text": "📂 View Projects", "callback_data": "view_projects"},
            {"text": "⏰ Today’s Tasks", "callback_data": "today_tasks"},
        ],
        [{"text": "📰 Daily Summary", "callback_data": "daily_summary"}, {"text": "🔍 Search Notes", "callback_data": "search"}],
        [{"text": "🔄 Continue Last Work", "callback_data": "continue"}, {"text": "⭐ Save Resource", "callback_data": "save_resource"}],
    ]
    return {"inline_keyboard": buttons}


def format_classification_response(payload: Dict[str, Any]) -> str:
    lines: List[str] = [
        f"*Category*: {payload.get('category')}",
        f"*Project*: {payload.get('project_name') or '-'}",
        f"*Title*: {payload.get('title') or '-'}",
        f"*Deadline*: {payload.get('deadline') or '-'}",
        f"*Priority*: {payload.get('priority') or '-'}",
        f"*Summary*: {payload.get('summary') or '-'}",
    ]
    return "\n".join(lines)


def format_report_message(period: str, report: Dict[str, Any]) -> str:
    items = report.get("items") or []
    title = {
        "morning": "🌅 Morning Summary",
        "afternoon": "🌤️ Afternoon Check-in",
        "night": "🌙 Night Report",
    }.get(period, period.capitalize())

    lines: List[str] = [title, "", report.get("summary", "-")]
    for item in items:
        lines.append(f"- {item}")
    return "\n".join(lines)
