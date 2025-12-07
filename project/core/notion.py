import logging
from typing import Any, Dict, Optional

from notion_client import Client

from project.config import get_settings

logger = logging.getLogger(__name__)


class NotionClient:
    def __init__(self, api_key: Optional[str] = None) -> None:
        settings = get_settings()
        self.client = Client(auth=api_key or settings.notion_api_key)
        self.settings = settings

    def upsert_project(self, name: str) -> str:
        """
        Find or create project by name. Returns page id.
        """
        db_id = self.settings.notion_projects_db_id
        if not db_id:
            logger.warning("Notion Projects DB ID not set. Skipping project linking.")
            return ""

        # 1. Search for existing project
        query = self.client.databases.query(
            **{"database_id": db_id, "filter": {"property": "Name", "title": {"equals": name}}}
        )
        if query["results"]:
            return query["results"][0]["id"]

        # 2. Create new project if not found
        page = self.client.pages.create(
            parent={"database_id": db_id},
            properties={
                "Name": {"title": [{"text": {"content": name}}]},
                "Status": {"select": {"name": "Active"}},  # Default status
            },
        )
        return page["id"]

    def create_entry(self, category: str, payload: Dict[str, Any]) -> str:
        """
        Generic dispatcher to correct Notion DB based on category.
        """
        db_map = {
            "todo": self.settings.notion_tasks_db_id,
            "idea": self.settings.notion_ideas_db_id,
            "resource": self.settings.notion_resources_db_id,
            "reflection": self.settings.notion_reflections_db_id,
            "insight": self.settings.notion_insights_db_id,
        }

        # Study is special: it could be a task or idea, but for now let's treat it as a task
        if category == "study":
            # Map study to tasks for now, or ideas with tag #study
            payload["tags"] = payload.get("tags", []) + ["Study"]
            return self.create_task(payload)

        category = category.lower()
        if category == "todo":
            return self.create_task(payload)
        elif category == "idea":
            return self.create_idea(payload)
        elif category == "resource":
            return self.create_resource(payload)
        elif category == "reflection":
            return self.create_reflection(payload)
        elif category == "insight":
            return self.create_insight(payload)
        
        raise ValueError(f"Unknown category: {category}")

    def create_task(self, payload: Dict[str, Any]) -> str:
        db_id = self.settings.notion_tasks_db_id
        if not db_id:
            raise ValueError("Tasks DB ID not set")

        props = {
            "Task": {"title": [{"text": {"content": payload.get("title", "Untitled Task")}}]},
            "Status": {"select": {"name": "Today"}},  # Default to Today
            "Priority": {"select": {"name": payload.get("priority", "Medium").capitalize()}},
        }
        
        if payload.get("deadline"):
            props["Due Date"] = {"date": {"start": payload["deadline"]}}
            
        if payload.get("summary"):
            props["Summary"] = {"rich_text": [{"text": {"content": payload["summary"]}}]}

        self._link_project(props, payload.get("project_name"))

        page = self.client.pages.create(parent={"database_id": db_id}, properties=props)
        return page["id"]

    def create_idea(self, payload: Dict[str, Any]) -> str:
        db_id = self.settings.notion_ideas_db_id
        if not db_id:
            raise ValueError("Ideas DB ID not set")

        props = {
            "Idea": {"title": [{"text": {"content": payload.get("title", "Untitled Idea")}}]},
        }
        
        if payload.get("context"):
            props["Context"] = {"rich_text": [{"text": {"content": payload["context"]}}]}
            
        if payload.get("tags"):
            props["Tags"] = {"multi_select": [{"name": tag} for tag in payload["tags"]]}

        self._link_project(props, payload.get("project_name"))

        page = self.client.pages.create(parent={"database_id": db_id}, properties=props)
        return page["id"]

    def create_resource(self, payload: Dict[str, Any]) -> str:
        db_id = self.settings.notion_resources_db_id
        if not db_id:
            raise ValueError("Resources DB ID not set")

        props = {
            "Title": {"title": [{"text": {"content": payload.get("title", "Untitled Resource")}}]},
            "Status": {"select": {"name": "To Read"}},
        }
        
        if payload.get("url"):
            props["Link"] = {"url": payload["url"]}
            
        if payload.get("summary"):
            props["Notes"] = {"rich_text": [{"text": {"content": payload["summary"]}}]}

        self._link_project(props, payload.get("project_name"))

        page = self.client.pages.create(parent={"database_id": db_id}, properties=props)
        return page["id"]

    def create_reflection(self, payload: Dict[str, Any]) -> str:
        db_id = self.settings.notion_reflections_db_id
        if not db_id:
            raise ValueError("Reflections DB ID not set")

        props = {
            "Entry": {"title": [{"text": {"content": payload.get("title", "Daily Reflection")}}]},
            "Date": {"date": {"start": payload.get("deadline") or "2024-01-01"}}, # Should use today's date if missing
        }
        
        if payload.get("summary"):
            props["Summary"] = {"rich_text": [{"text": {"content": payload["summary"]}}]}

        # Reflections might not need project linking, but can add if needed
        
        page = self.client.pages.create(parent={"database_id": db_id}, properties=props)
        return page["id"]

    def create_insight(self, payload: Dict[str, Any]) -> str:
        """
        Create an entry in the Insights DB.
        """
        db_id = self.settings.notion_insights_db_id
        if not db_id:
            raise ValueError("Notion insights DB id missing")

        project_id = self._link_project(payload.get("project_name"))
        
        properties = {
            "Insight": {"title": [{"text": {"content": payload.get("title", "Untitled Insight")}}]},
            "Tags": {"multi_select": [{"name": tag} for tag in payload.get("tags", [])]},
            "Content": {"rich_text": [{"text": {"content": payload.get("summary") or ""}}]},
        }
        
        if project_id:
            properties["Project"] = {"relation": [{"id": project_id}]}

        page = self.client.pages.create(
            parent={"database_id": db_id},
            properties=properties,
        )
        return page["id"]

    def _link_project(self, project_name: Optional[str]) -> Optional[str]:
        if project_name:
            project_id = self.upsert_project(project_name)
            if project_id:
                return project_id
        return None
