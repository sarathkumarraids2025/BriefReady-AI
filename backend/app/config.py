"""Centralized configuration for BriefReady AI backend."""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
# Load .env from project root or backend folder if present
load_dotenv(BASE_DIR / ".env")
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class Settings:
    APP_NAME: str = "BriefReady AI"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = os.getenv("APP_ENV", "development")

    # Database: PostgreSQL recommended for production; SQLite for local dev fallback
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(BASE_DIR / 'backend' / 'briefready_dev.db').as_posix()}",
    )

    @property
    def db_backend(self) -> str:
        if self.DATABASE_URL.startswith("postgresql"):
            return "postgresql"
        if self.DATABASE_URL.startswith("sqlite"):
            return "sqlite_dev_fallback"
        return "custom"

    # LLM Provider configuration
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "none").strip().lower()
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "").strip()
    LLM_MODEL: str = os.getenv("LLM_MODEL", "").strip()
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "").strip()

    @property
    def llm_configured(self) -> bool:
        return self.LLM_PROVIDER in {"gemini", "openai", "groq", "openrouter", "openai_compatible"} and bool(
            self.LLM_API_KEY
        )

    @property
    def effective_llm_model(self) -> str:
        if self.LLM_MODEL:
            return self.LLM_MODEL
        defaults = {
            "gemini": "gemini-2.0-flash",
            "openai": "gpt-4o-mini",
            "groq": "llama-3.3-70b-versatile",
            "openrouter": "meta-llama/llama-3.3-70b-instruct",
            "openai_compatible": "default",
        }
        return defaults.get(self.LLM_PROVIDER, "deterministic_nlp")

    # Uploads
    MAX_UPLOAD_MB: int = int(os.getenv("MAX_UPLOAD_MB", "10"))
    ALLOWED_UPLOAD_EXTS: List[str] = [".pdf", ".docx", ".txt", ".md", ".png", ".jpg", ".jpeg", ".webp"]
    UPLOAD_DIR: Path = BASE_DIR / "backend" / "uploads"

    # OCR
    TESSERACT_CMD: str = os.getenv("TESSERACT_CMD", "").strip()

    # CORS
    @property
    def cors_origins(self) -> List[str]:
        raw = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        return [o.strip() for o in raw.split(",") if o.strip()]


settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
