from typing import List
from pathlib import Path

from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from policy_compliance_assistant.app.config.settings import EMBEDDING_MODEL


class VectorStoreManager:
    """
    Handles creation, saving, and loading of the FAISS vector store.
    """

    def __init__(self, persist_path: str):
        self.persist_path = Path(persist_path)

        self.embeddings = OpenAIEmbeddings(
            model=EMBEDDING_MODEL
        )

    def create_vector_store(self, documents: List[Document]) -> FAISS:
        """
        Create FAISS vector store from document chunks.
        """

        vector_store = FAISS.from_documents(
            documents,
            self.embeddings
        )

        return vector_store

    def save_vector_store(self, vector_store: FAISS):
        """
        Persist FAISS index locally.
        """

        self.persist_path.mkdir(parents=True, exist_ok=True)

        vector_store.save_local(str(self.persist_path))

    def load_vector_store(self) -> FAISS:
        """
        Load existing FAISS index from disk.
        """

        vector_store = FAISS.load_local(
            str(self.persist_path),
            self.embeddings,
            allow_dangerous_deserialization=True
        )

        return vector_store