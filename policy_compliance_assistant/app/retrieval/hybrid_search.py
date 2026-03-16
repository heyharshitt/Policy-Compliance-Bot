from typing import List, Dict
from langchain_core.documents import Document

from policy_compliance_assistant.app.retrieval.vector_store import VectorStoreManager
from policy_compliance_assistant.app.retrieval.bm25_search import BM25Search
from policy_compliance_assistant.app.config.settings import (
    VECTOR_STORE_PATH,
    SEMANTIC_K,
    BM25_K,
    FINAL_K
)

class HybridSearch:
    """
    Hybrid retrieval combining FAISS semantic search + BM25 lexical search.
    """

    def __init__(self):

        # Load FAISS vector store
        vector_manager = VectorStoreManager(persist_path=VECTOR_STORE_PATH)
        self.vector_store = vector_manager.load_vector_store()

        # Load all stored documents
        self.documents = list(self.vector_store.docstore._dict.values())

        # Initialize BM25
        self.bm25 = BM25Search(self.documents)

    def semantic_search(self, query: str, k: int = 10):

        return self.vector_store.similarity_search_with_score(
            query,
            k=k
        )

    def bm25_search(self, query: str, k: int = 10):

        return self.bm25.search(query, k)

    def reciprocal_rank_fusion(
        self,
        bm25_results: List[Document],
        semantic_results: List,
        k: int = 60
    ) -> List[Document]:

        scores: Dict[str, float] = {}
        doc_map: Dict[str, Document] = {}

        # BM25 ranks
        for rank, doc in enumerate(bm25_results):

            chunk_id = doc.metadata["chunk_id"]

            doc_map[chunk_id] = doc

            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)

        # Semantic ranks
        for rank, (doc, _) in enumerate(semantic_results):

            chunk_id = doc.metadata["chunk_id"]

            doc_map[chunk_id] = doc

            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)

        ranked = sorted(
            scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return [doc_map[doc_id] for doc_id, _ in ranked]

    def retrieve(self, query: str, k: int = FINAL_K) -> List[Document]:
        """
        Perform hybrid retrieval.
        """

        semantic_results = self.semantic_search(query, k=SEMANTIC_K)

        bm25_results = self.bm25_search(query, k=BM25_K)

        fused_results = self.reciprocal_rank_fusion(
            bm25_results,
            semantic_results
        )

        return fused_results[:FINAL_K]