from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parents[2]

# Data paths
RAW_DATA_PATH = BASE_DIR.parent / "raw_data"
VECTOR_STORE_PATH = BASE_DIR / "vector_store"

# OpenAI configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Retrieval settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Retrieval parameters
TOP_K = 5