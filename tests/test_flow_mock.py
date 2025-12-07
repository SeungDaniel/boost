import unittest
from unittest.mock import MagicMock, patch
from project.core.classifier import Classifier
from project.core.notion import NotionClient
from project.core.schemas import ClassificationResult

class TestCoreFlow(unittest.TestCase):
    @patch("project.core.classifier.get_settings")
    @patch("project.core.classifier.OpenAI")
    def test_classifier(self, mock_openai, mock_get_settings):
        # Mock Settings
        mock_settings = MagicMock()
        mock_settings.openai_api_key = "fake-key"
        mock_get_settings.return_value = mock_settings

        # Mock OpenAI response
        mock_completion = MagicMock()
        mock_completion.choices[0].message.content = """
        {
            "category": "todo",
            "project_name": "WildOrchard",
            "title": "Buy milk",
            "summary": "Buy milk from the store",
            "deadline": "2024-12-01",
            "priority": "High",
            "tags": ["personal"]
        }
        """
        mock_openai.return_value.chat.completions.create.return_value = mock_completion

        classifier = Classifier()
        result = classifier.classify("Buy milk tomorrow")
        
        self.assertEqual(result["category"], "todo")
        self.assertEqual(result["project_name"], "WildOrchard")
        self.assertEqual(result["priority"], "High")

    @patch("project.core.notion.get_settings")
    @patch("project.core.notion.Client")
    def test_notion_create_task(self, mock_notion_client, mock_get_settings):
        # Mock Settings
        mock_settings = MagicMock()
        mock_settings.notion_api_key = "fake-key"
        mock_settings.notion_tasks_db_id = "tasks-db"
        mock_settings.notion_projects_db_id = "projects-db"
        mock_get_settings.return_value = mock_settings

        # Mock Notion Client
        mock_client_instance = MagicMock()
        mock_notion_client.return_value = mock_client_instance
        
        # Mock upsert_project query result (found)
        mock_client_instance.databases.query.return_value = {"results": [{"id": "proj-123"}]}
        
        # Mock page create
        mock_client_instance.pages.create.return_value = {"id": "page-123"}

        notion = NotionClient(api_key="fake")
        # notion.settings is already set via init calling get_settings, which is mocked.
        
        payload = {
            "category": "todo",
            "project_name": "WildOrchard",
            "title": "Buy milk",
            "summary": "Buy milk",
            "deadline": "2024-12-01",
            "priority": "High"
        }

        page_id = notion.create_entry("todo", payload)
        
        self.assertEqual(page_id, "page-123")
        
        # Verify create was called with correct DB ID and properties
        mock_client_instance.pages.create.assert_called()
        call_args = mock_client_instance.pages.create.call_args[1]
        self.assertEqual(call_args["parent"]["database_id"], "tasks-db")
        self.assertEqual(call_args["properties"]["Task"]["title"][0]["text"]["content"], "Buy milk")
        self.assertEqual(call_args["properties"]["Project"]["relation"][0]["id"], "proj-123")

if __name__ == "__main__":
    unittest.main()
