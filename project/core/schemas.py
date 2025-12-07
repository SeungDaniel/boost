from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class Category(str, Enum):
    TODO = "todo"
    IDEA = "idea"
    RESOURCE = "resource"
    REFLECTION = "reflection"
    INSIGHT = "insight"
    STUDY = "study"
    SEARCH = "search"


class Priority(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class TaskStatus(str, Enum):
    TODAY = "Today"
    WEEK = "Week"
    LATER = "Later"
    DONE = "Done"


class ClassificationResult(BaseModel):
    category: Category = Field(..., description="The classification category of the input")
    project_name: Optional[str] = Field(None, description="The name of the related project, if any")
    title: str = Field(..., description="A concise title for the entry")
    summary: str = Field(..., description="A short summary or description")
    deadline: Optional[str] = Field(None, description="ISO 8601 date string (YYYY-MM-DD) if a deadline exists")
    priority: Priority = Field(Priority.MEDIUM, description="The estimated priority")
    tags: List[str] = Field(default_factory=list, description="Relevant tags")
    context: Optional[str] = Field(None, description="Full context or original text if needed for rich text fields")
    url: Optional[str] = Field(None, description="URL if the input is a resource or link")
