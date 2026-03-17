from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parents[2]

# Data paths
# RAW_DATA_PATH = BASE_DIR.parent / "raw_data"
# VECTOR_STORE_PATH = BASE_DIR / "vector_store"
RAW_DATA_PATH = "raw_data"
VECTOR_STORE_PATH = "policy_compliance_assistant/vector_store"

# OpenAI configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = "gpt-4o-mini"
EMBEDDING_MODEL = "text-embedding-3-small"

# Retrieval settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Retrieval parameters
SEMANTIC_K = 10
BM25_K = 10
FINAL_K = 5