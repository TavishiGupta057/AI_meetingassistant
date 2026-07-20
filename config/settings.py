"""Configuration settings for the AI Meeting Assistant"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "ai_meeting_assistant.db"


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"
    )
    
    # FastAPI
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_TITLE: str = "AI Meeting Assistant API"
    API_VERSION: str = "1.0.0"
    
    # Streamlit
    STREAMLIT_HOST: str = "localhost"
    STREAMLIT_PORT: int = 8501
    
    # File Upload
    MAX_FILE_SIZE_MB: int = 500
    ALLOWED_AUDIO_FORMATS: list = ["mp3", "wav", "m4a", "flac"]
    ALLOWED_VIDEO_FORMATS: list = ["mp4", "avi", "mov"]
    UPLOAD_DIR: str = "uploads"
    
    # Whisper Settings
    WHISPER_MODEL: str = "large-v3"
    WHISPER_DEVICE: str = "cuda"  # or "cpu"
    WHISPER_LANGUAGE: Optional[str] = None  # None for auto-detect
    
    # Pyannote Settings
    PYANNOTE_MODEL: str = "pyannote/speaker-diarization-3.1"
    PYANNOTE_HF_TOKEN: str = os.getenv("HF_TOKEN", "")
    
    # Embedding Model
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # FAISS
    FAISS_INDEX_PATH: str = "data/faiss_index.bin"
    FAISS_METADATA_PATH: str = "data/faiss_metadata.pkl"
    
    # LLM Settings
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")  # "gemini" or "openai"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GEMINI_MODEL: str = "gemini-2.5-pro"
    OPENAI_MODEL: str = "gpt-4-turbo"
    
    # Gmail API
    GMAIL_CREDENTIALS_FILE: str = "credentials/gmail_credentials.json"
    GMAIL_TOKEN_FILE: str = "credentials/token.json"
    
    # RAG Settings
    RAG_CHUNK_SIZE: int = 500
    RAG_CHUNK_OVERLAP: int = 50
    RAG_TOP_K: int = 5
    RAG_SIMILARITY_THRESHOLD: float = 0.5
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "logs"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
