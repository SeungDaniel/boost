import unittest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from project.app import app

class TestWebhook(unittest.TestCase):
    @patch("project.routes.telegram_webhook.get_settings")
    @patch("project.routes.telegram_webhook.classifier")
    @patch("project.routes.telegram_webhook.notion")
    @patch("project.routes.telegram_webhook.rag")
    @patch("project.routes.telegram_webhook.send_message_async")
    def test_webhook_background_task(self, mock_send, mock_rag, mock_notion, mock_classifier, mock_get_settings):
        # Mock Settings
        mock_settings = MagicMock()
        mock_settings.telegram_webhook_secret = "secret"
        mock_settings.telegram_bot_token = "token"
        mock_get_settings.return_value = mock_settings

        # Mock Classifier
        mock_classifier.classify.return_value = {
            "category": "todo",
            "title": "Test Task",
            "project_name": "Test Project"
        }

        client = TestClient(app)
        
        # Payload
        payload = {
            "update_id": 123,
            "message": {
                "message_id": 1,
                "chat": {"id": 999},
                "text": "Buy milk"
            }
        }
        headers = {"X-Telegram-Bot-Api-Secret-Token": "secret"}

        response = client.post("/telegram/webhook", json=payload, headers=headers)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True})

        # Verify Classifier was called
        mock_classifier.classify.assert_called_once()

        # Verify Notion and RAG were called in background
        mock_notion.create_entry.assert_called_once()
        mock_rag.add_entry.assert_called_once()
        
        # Verify Reply was sent
        mock_send.assert_called_once()
        args = mock_send.call_args[1]
        self.assertIn("Saving to Notion & Indexing", args["text"])

    @patch("project.routes.telegram_webhook.get_settings")
    @patch("project.routes.telegram_webhook.classifier")
    @patch("project.routes.telegram_webhook.notion")
    @patch("project.routes.telegram_webhook.rag")
    @patch("project.routes.telegram_webhook.send_message_async")
    def test_webhook_search(self, mock_send, mock_rag, mock_notion, mock_classifier, mock_get_settings):
        # Mock Settings
        mock_settings = MagicMock()
        mock_settings.telegram_webhook_secret = "secret"
        mock_settings.telegram_bot_token = "token"
        mock_get_settings.return_value = mock_settings

        # Mock Classifier
        mock_classifier.classify.return_value = {
            "category": "search",
            "title": "Search Query",
            "summary": "Looking for milk"
        }
        
        # Mock RAG Search
        mock_rag.search.return_value = "You bought milk yesterday."

        client = TestClient(app)
        
        # Payload
        payload = {
            "update_id": 124,
            "message": {
                "message_id": 2,
                "chat": {"id": 999},
                "text": "When did I buy milk?"
            }
        }
        headers = {"X-Telegram-Bot-Api-Secret-Token": "secret"}

        response = client.post("/telegram/webhook", json=payload, headers=headers)
        
        self.assertEqual(response.status_code, 200)

        # Verify RAG search was called (Synchronously in this flow)
        mock_rag.search.assert_called_once_with("When did I buy milk?")
        
        # Verify Reply was sent with answer
        mock_send.assert_called_once()
        args = mock_send.call_args[1]
        self.assertIn("You bought milk yesterday", args["text"])

if __name__ == "__main__":
    unittest.main()
