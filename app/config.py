"""إعدادات التطبيق — كل حاجة من متغيرات البيئة."""
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = BACKEND_DIR.parent


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


class Settings:
    """إعدادات واحدة تُقرأ مرة عند الإقلاع."""

    def __init__(self) -> None:
        self.data_dir = Path(_env("DATA_DIR", str(BACKEND_DIR / "data")))
        self.frontend_dir = Path(_env("FRONTEND_DIR", str(BASE_DIR / "frontend")))
        self.documents_dir = Path(_env("DOCUMENTS_DIR", str(self.data_dir / "documents")))
        self.chroma_dir = Path(_env("CHROMA_DIR", str(self.data_dir / "chroma")))
        self.sqlite_path = Path(_env("SQLITE_PATH", str(self.data_dir / "support.db")))

        # vector store: chroma | pgvector | none
        self.vector_store = _env("VECTOR_STORE", "chroma").lower()
        self.chroma_collection = _env("CHROMA_COLLECTION", "ferp_kb")
        self.pg_dsn = _env("PG_DSN", "")  # مثال: postgresql://ferp:ferp@pgvector:5432/ferp

        # embeddings: local | openai | hash
        self.embedding_provider = _env("EMBEDDING_PROVIDER", "local").lower()
        self.embedding_model = _env(
            "EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        self.embedding_dim = _env_int("EMBEDDING_DIM", 384)

        # LLM: ollama | openai | anthropic | extractive
        self.llm_provider = _env("LLM_PROVIDER", "extractive").lower()
        self.llm_model = _env("LLM_MODEL", "")
        self.ollama_base_url = _env("OLLAMA_BASE_URL", "http://ollama:11434")
        self.openai_base_url = _env("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.openai_api_key = _env("OPENAI_API_KEY", "")
        self.anthropic_base_url = _env("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
        self.anthropic_api_key = _env("ANTHROPIC_API_KEY", "")
        self.gemini_api_key = _env("GEMINI_API_KEY", "")
        self.groq_api_key = _env("GROQ_API_KEY", "")
        self.groq_base_url = _env("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
        self.gemini_base_url = _env("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")
        self.llm_timeout = _env_float("LLM_TIMEOUT", 60.0)
        self.llm_temperature = _env_float("LLM_TEMPERATURE", 0.1)

        # retrieval
        self.top_k = _env_int("TOP_K", 5)
        self.min_confidence = _env_float("MIN_CONFIDENCE", 0.35)
        self.chunk_size = _env_int("CHUNK_SIZE", 700)
        self.chunk_overlap = _env_int("CHUNK_OVERLAP", 120)
        self.bm25_weight = _env_float("BM25_WEIGHT", 1.0)
        self.vector_weight = _env_float("VECTOR_WEIGHT", 1.0)

        # التصميم والدعم
        self.support_chat_url = _env(
            "SUPPORT_CHAT_URL", "https://tawk.to/chat/6061c9a5067c2605c0bd4bcf/1f1uvncno"
        )
        self.support_whatsapp = _env("SUPPORT_WHATSAPP", "201029927423")
        self.support_phone = _env("SUPPORT_PHONE", "+201029927423")
        self.support_email = _env("SUPPORT_EMAIL", "ferp@ultimate-eg.net")
        self.brand_name = _env("BRAND_NAME", "فيرب")
        self.admin_token = _env("ADMIN_TOKEN", "change-me")

        # إعدادات الحفظ
        self.max_message_chars = _env_int("MAX_MESSAGE_CHARS", 1000)
        self.rate_limit_per_minute = _env_int("RATE_LIMIT_PER_MINUTE", 20)

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        if self.vector_store == "chroma":
            self.chroma_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
