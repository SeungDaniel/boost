import os
import logging
from typing import Dict, Any

from llama_index.core import VectorStoreIndex, Document, StorageContext, load_index_from_storage, Settings
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

from project.config import get_settings

logger = logging.getLogger(__name__)

class RAGEngine:
    def __init__(self, storage_dir: str = "./storage"):
        self.storage_dir = storage_dir
        self._configure_settings()
        self.index = self._load_or_create_index()

    def _configure_settings(self):
        app_settings = get_settings()
        if not app_settings.openai_api_key:
            logger.warning("OpenAI API Key not found. RAG will not work.")
            return
        
        Settings.llm = OpenAI(model="gpt-4o", api_key=app_settings.openai_api_key)
        Settings.embed_model = OpenAIEmbedding(model="text-embedding-3-small", api_key=app_settings.openai_api_key)

    def _load_or_create_index(self) -> VectorStoreIndex:
        if not os.path.exists(self.storage_dir):
            logger.info("Creating new RAG index")
            return VectorStoreIndex.from_documents([])
        
        try:
            storage_context = StorageContext.from_defaults(persist_dir=self.storage_dir)
            return load_index_from_storage(storage_context)
        except Exception as e:
            logger.error(f"Failed to load index: {e}. Creating new one.")
            return VectorStoreIndex.from_documents([])

    def add_entry(self, text: str, metadata: Dict[str, Any]):
        """
        Add a new entry to the vector store.
        """
        try:
            doc = Document(text=text, extra_info=metadata)
            self.index.insert(doc)
            self.index.storage_context.persist(persist_dir=self.storage_dir)
            logger.info(f"Indexed document: {text[:20]}...")
        except Exception as e:
            logger.error(f"Failed to index document: {e}")

    def search(self, query_text: str) -> str:
        """
        Search the vector store and return an answer.
        """
        try:
            query_engine = self.index.as_query_engine()
            response = query_engine.query(query_text)
            return str(response)
        except Exception as e:
            logger.error(f"Failed to search: {e}")
            return "검색 중 오류가 발생했습니다."
