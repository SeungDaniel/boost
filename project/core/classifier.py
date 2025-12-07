import json
import logging
from typing import Any, Dict

from openai import OpenAI

from project.config import get_settings
from project.core.prompts import CLASSIFICATION_SYSTEM_PROMPT
from project.core.schemas import ClassificationResult

logger = logging.getLogger(__name__)


class Classifier:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)

    def classify(self, text: str) -> Dict[str, Any]:
        """
        Returns structured classification JSON validated by ClassificationResult.
        """
        completion = self.client.chat.completions.create(
            model="gpt-4o",
            temperature=0.2,
            messages=[
                {"role": "system", "content": CLASSIFICATION_SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            response_format={"type": "json_object"},
        )
        content = completion.choices[0].message.content or "{}"
        try:
            data = json.loads(content)
            # Validate with Pydantic
            result = ClassificationResult(**data)
            return result.model_dump()
        except (json.JSONDecodeError, ValueError) as e:
            logger.error("Invalid JSON or schema validation failed: %s", content)
            # Fallback or re-raise. For now, re-raise to see errors.
            raise e
