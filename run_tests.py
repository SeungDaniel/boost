import os
import sys
import unittest

# Set dummy env vars to pass Pydantic validation
os.environ["NOTION_API_KEY"] = "fake"
os.environ["NOTION_PROJECTS_DB_ID"] = "fake"
os.environ["NOTION_TASKS_DB_ID"] = "fake"
os.environ["NOTION_IDEAS_DB_ID"] = "fake"
os.environ["NOTION_RESOURCES_DB_ID"] = "fake"
os.environ["NOTION_REFLECTIONS_DB_ID"] = "fake"
os.environ["OPENAI_API_KEY"] = "fake"

# Now we can import the test module which imports app
from tests.test_webhook_mock import TestWebhook

if __name__ == "__main__":
    unittest.main()
