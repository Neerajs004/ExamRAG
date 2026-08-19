import os
from typing import List, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """ExamRAG Application Configuration Settings using Pydantic."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # General App Settings
    PROJECT_NAME: str = "ExamRAG"
    ENV: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api"

    # Vector Database Settings (Qdrant)
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: str = ""
    QDRANT_COLLECTION_NAME: str = "examrag_documents"

    # PostgreSQL Database Settings
    POSTGRES_USER: str = "examrag"
    POSTGRES_PASSWORD: str = "examrag_password"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "examrag_db"
    DATABASE_URL: str = "sqlite+aiosqlite:///./examrag.db"

    # Embedding Configuration
    EMBEDDING_PROVIDER: str = "sentence-transformers"
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    EMBEDDING_API_KEY: str = ""

    # Chunking Configuration
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    MIN_CHUNK_SIZE: int = 50

    # Retrieval Configuration
    TOP_K_RETRIEVAL: int = 10
    TOP_K_RERANKED: int = 5
    HYBRID_SEARCH_ENABLED: bool = True
    RERANKER_ENABLED: bool = True
    RERANKER_MODEL_NAME: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    SIMILARITY_THRESHOLD: float = 0.35

    # LLM Provider Configuration
    LLM_PROVIDER: str = "mock"
    LLM_MODEL_NAME: str = "gemini-1.5-flash"
    LLM_API_KEY: str = ""
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 1024

    # CORS Origins
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            import json
            if isinstance(v, str):
                return json.loads(v)
            return v
        raise ValueError(v)


settings = Settings()
