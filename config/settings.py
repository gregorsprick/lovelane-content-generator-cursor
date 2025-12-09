import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
STAGING_DIR = DATA_DIR / "staging"
EXAMPLES_DIR = DATA_DIR / "examples"
EMBEDDINGS_CACHE_DIR = DATA_DIR / "embeddings_cache"

# API Keys
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")

# Google Sheets
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")  # From Sheet URL
SHEET_INSERT_MARKER = "INSERT_HERE"  # Marker to indicate where to insert new content

# Generation settings
# Note: Using Opus because Sonnet 3.5 requires upgraded API access
# To upgrade: Visit https://console.anthropic.com/ and check your plan
CLAUDE_MODEL = "claude-sonnet-4-20250514"  # Claude Sonnet 4.5 (high quality)
CLAUDE_MAX_TOKENS = 8000  # Increased for multi-page LoveFacts
CLAUDE_TEMPERATURE = 0.7

# Embeddings settings
OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
DUPLICATE_SIMILARITY_THRESHOLD = 0.80  # 80% similarity

# Validation settings
MIN_TEXT_LENGTH = 10
MAX_TEXT_LENGTH = 10000  # Increased for interactive multi-page LoveFacts
ALLOWED_LANGUAGES = ["de", "en"]

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Content Set Generation
CONTENT_SET_MIN_TYPES = 4
CONTENT_SET_MAX_TYPES = 4
CONTENT_SET_REQUIRED_TYPES = ["Talk", "LoveFact"]  # Must include these (except for Fun categories)
