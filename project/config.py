from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API keys and tokens
    openai_api_key: str = Field(default="")  # fill in
    telegram_bot_token: str = Field(default="")  # fill in
    telegram_default_chat_id: int | None = Field(default=None)
    telegram_webhook_secret: str = Field(default="", description="Shared secret in X-Telegram-Bot-Api-Secret-Token header")
    notion_api_key: str

    # Notion database ids
    notion_projects_db_id: str
    notion_tasks_db_id: str
    notion_ideas_db_id: str
    notion_resources_db_id: str
    notion_reflections_db_id: str
    notion_insights_db_id: str

    # Scheduler
    timezone: str = Field(default="Asia/Seoul")

    # HTTP
    base_url: str = Field(default="http://localhost:8000")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
