from pathlib import Path
from typing import List

from langchain_community.document_loaders import Docx2txtLoader
from langchain_core.documents import Document

from policy_compliance_assistant.app.config.policy_mapping import get_categories_for_file

class PolicyDocumentLoader:
    """
    Loads DOCX policy documents and attaches metadata.
    """

    def __init__(self, data_path: str):
        self.data_path = Path(data_path)

    def _build_metadata(self, file_path: Path) -> dict:
        """
        Create metadata for each document.
        """

        file_name = file_path.name

        categories = get_categories_for_file(file_name)

        metadata = {
            "policy_name": file_name.replace(".docx", "").replace("-", " "),
            "policy_categories": categories,
            "source_file": file_name,
            "file_path": str(file_path),
        }

        return metadata

    def load_documents(self) -> List[Document]:
        """
        Load all DOCX files and return LangChain Documents.
        """

        documents = []

        for file_path in self.data_path.glob("*.docx"):

            loader = Docx2txtLoader(str(file_path))
            docs = loader.load()

            metadata = self._build_metadata(file_path)

            for doc in docs:
                doc.metadata.update(metadata)
                documents.append(doc)

        return documents