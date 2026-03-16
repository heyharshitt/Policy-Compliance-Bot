from typing import List
import uuid

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from policy_compliance_assistant.app.config.settings import CHUNK_SIZE, CHUNK_OVERLAP


class PolicyChunker:
    """
    Splits policy documents into smaller chunks for embedding and retrieval.
    Metadata from the original document is preserved for every chunk.
    """

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=[
                "\n\n",   # paragraph
                "\n",     # line
                ". ",     # sentence
                " ",      # word
            ],
        )

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks while preserving metadata.
        """

        chunks = self.text_splitter.split_documents(documents)

        processed_chunks = []

        for idx, chunk in enumerate(chunks):

            # copy metadata
            metadata = dict(chunk.metadata)

            # add chunk id
            metadata["chunk_id"] = str(uuid.uuid4())

            processed_chunks.append(
                Document(
                    page_content=chunk.page_content,
                    metadata=metadata
                )
            )

        return processed_chunks