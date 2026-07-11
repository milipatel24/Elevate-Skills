import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Elevate Skills")
DATABASE_URL = os.getenv("DATABASE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 15))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))
ACTION_TOKEN_EXPIRE_HOURS = int(os.getenv("ACTION_TOKEN_EXPIRE_HOURS", 24))

# SMTP Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set in .env file")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is not set in .env file")


# Admin user configuration for seeding the database
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
ADMIN_FULL_NAME = os.getenv("ADMIN_FULL_NAME", "Super Admin")
ADMIN_PHONE = os.getenv("ADMIN_PHONE")
ADMIN_GENDER = os.getenv("ADMIN_GENDER", "male")
ADMIN_DOB = os.getenv("ADMIN_DOB", "1990-01-01")


# Add these alongside your existing config variables

# ADD these 3 lines with your other os.getenv() calls
CLOUDINARY_CLOUD_NAME: str = os.getenv("CLOUDINARY_CLOUD_NAME", "")
CLOUDINARY_API_KEY: str    = os.getenv("CLOUDINARY_API_KEY", "")
CLOUDINARY_API_SECRET: str = os.getenv("CLOUDINARY_API_SECRET", "")

if not CLOUDINARY_CLOUD_NAME:
    raise ValueError("CLOUDINARY_CLOUD_NAME is not set.")
if not CLOUDINARY_API_KEY:
    raise ValueError("CLOUDINARY_API_KEY is not set.")
if not CLOUDINARY_API_SECRET:
    raise ValueError("CLOUDINARY_API_SECRET is not set.")

# Groq LLM
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_TEMPERATURE: float = float(os.getenv("GROQ_TEMPERATURE", "0.2"))
GROQ_MAX_TOKENS: int = int(os.getenv("GROQ_MAX_TOKENS", "700"))

# ChromaDB
CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
CHROMA_COLLECTION_NAME: str = os.getenv("CHROMA_COLLECTION_NAME", "course_documents")

# Embeddings
EMBEDDING_MODEL_NAME: str = os.getenv(
    "EMBEDDING_MODEL_NAME",
    "sentence-transformers/all-MiniLM-L6-v2",
)

# File storage. Relative paths are resolved from backend/app so uploaded
# documents live inside app/uploads by default.
USE_LOCAL_STORAGE: bool = os.getenv("USE_LOCAL_STORAGE", "false").lower() == "true"
APP_DIR = Path(__file__).resolve().parents[1]
_local_upload_dir = Path(os.getenv("LOCAL_UPLOAD_DIR", "./uploads"))
if not _local_upload_dir.is_absolute():
    _local_upload_dir = APP_DIR / _local_upload_dir
LOCAL_UPLOAD_DIR: str = str(_local_upload_dir.resolve())

# RAG settings
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "150"))
RETRIEVAL_TOP_K: int = int(os.getenv("RETRIEVAL_TOP_K", "6"))
RETRIEVAL_RETURN_K: int = int(os.getenv("RETRIEVAL_RETURN_K", "3"))
CHAT_MEMORY_EXCHANGES: int = int(os.getenv("CHAT_MEMORY_EXCHANGES", "10"))
