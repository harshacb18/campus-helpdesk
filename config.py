import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
DOCUMENT_DIR = DATA_DIR / "documents"
SAMPLE_DOCUMENT_DIR = BASE_DIR / "documents"
CHROMA_DIR = DATA_DIR / "chroma"
LOG_DIR = BASE_DIR / "logs"
DB_PATH = DATA_DIR / "campus_helpdesk.db"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
POLICY_SPECIALIST_URL = os.getenv("POLICY_SPECIALIST_URL", "http://127.0.0.1:8001")
A2A_TIMEOUT_SECONDS = float(os.getenv("A2A_TIMEOUT_SECONDS", "30"))
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")
N8N_APPROVAL_WEBHOOK_URL = os.getenv("N8N_APPROVAL_WEBHOOK_URL", "")


def require_groq_api_key() -> str:
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Add your Groq API key to the project .env file."
        )
    return GROQ_API_KEY


for directory in (DATA_DIR, DOCUMENT_DIR, SAMPLE_DOCUMENT_DIR, CHROMA_DIR, LOG_DIR):
    directory.mkdir(parents=True, exist_ok=True)
