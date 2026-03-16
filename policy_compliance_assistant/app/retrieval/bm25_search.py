from typing import List
from rank_bm25 import BM25Okapi
from langchain_core.documents import Document


class BM25Search:
    """
    BM25 lexical search over policy chunks.
    """

    def __init__(self, documents: List[Document]):

        self.documents = documents

        self.tokenized_corpus = [
            doc.page_content.lower().split()
            for doc in documents
        ]

        self.bm25 = BM25Okapi(self.tokenized_corpus)

    def search(self, query: str, k: int = 10) -> List[Document]:
        """
        Perform BM25 keyword search.
        """

        tokenized_query = query.lower().split()

        scores = self.bm25.get_scores(tokenized_query)

        ranked = sorted(
            zip(self.documents, scores),
            key=lambda x: x[1],
            reverse=True
        )

        return [doc for doc, _ in ranked[:k]]