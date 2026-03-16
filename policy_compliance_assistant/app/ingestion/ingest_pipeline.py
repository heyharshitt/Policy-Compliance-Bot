from policy_compliance_assistant.app.ingestion.loader import PolicyDocumentLoader
from policy_compliance_assistant.app.ingestion.chunker import PolicyChunker
from policy_compliance_assistant.app.retrieval.vector_store import VectorStoreManager
from policy_compliance_assistant.app.config.settings import RAW_DATA_PATH, VECTOR_STORE_PATH


def run_ingestion_pipeline():
    """
    Runs the complete ingestion pipeline:
    Loader -> Chunker -> Embeddings -> FAISS storage
    """

    print("Starting ingestion pipeline...")

    # 1 Load documents
    loader = PolicyDocumentLoader(data_path=RAW_DATA_PATH)
    documents = loader.load_documents()

    print(f"Loaded {len(documents)} policy documents")

    # 2 Chunk documents
    chunker = PolicyChunker()
    chunks = chunker.split_documents(documents)

    print(f"Generated {len(chunks)} chunks")

    # 3 Create vector store
    vector_manager = VectorStoreManager(persist_path=VECTOR_STORE_PATH)

    vector_store = vector_manager.create_vector_store(chunks)

    # 4 Save index
    vector_manager.save_vector_store(vector_store)

    print("Vector store created and saved successfully")


if __name__ == "__main__":
    run_ingestion_pipeline()