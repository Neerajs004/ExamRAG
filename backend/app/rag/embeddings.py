import os
from typing import List
from sentence_transformers import SentenceTransformer
from app.config import settings
from app.core.logging import logger

_EMBEDDING_MODEL_INSTANCE = None


def get_embedding_model() -> SentenceTransformer:
    """Singleton loader for the SentenceTransformer model to prevent reloading."""
    global _EMBEDDING_MODEL_INSTANCE
    if _EMBEDDING_MODEL_INSTANCE is None:
        model_name = settings.EMBEDDING_MODEL_NAME
        logger.info(f"Loading SentenceTransformer embedding model: '{model_name}'...")
        _EMBEDDING_MODEL_INSTANCE = SentenceTransformer(model_name)
        dim = getattr(_EMBEDDING_MODEL_INSTANCE, "get_embedding_dimension", _EMBEDDING_MODEL_INSTANCE.get_sentence_embedding_dimension)()
        logger.info(f"Loaded '{model_name}' (dimension={dim})")
    return _EMBEDDING_MODEL_INSTANCE


class EmbeddingProvider:
    """Configurable embedding provider supporting local SentenceTransformers and cloud APIs."""

    def __init__(self, provider: str = None, model_name: str = None):
        self.provider = provider or settings.EMBEDDING_PROVIDER
        self.model_name = model_name or settings.EMBEDDING_MODEL_NAME
        self._model = get_embedding_model()
        self.dimension = getattr(self._model, "get_embedding_dimension", self._model.get_sentence_embedding_dimension)()

    def get_dimension(self) -> int:
        """Return the actual vector embedding dimension for the model."""
        return self.dimension

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding vector for a single string query."""
        if not text or not text.strip():
            return [0.0] * self.dimension

        vector = self._model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
        return vector.tolist()

    def embed_documents(self, texts: List[str], batch_size: int = None) -> List[List[float]]:
        """Generate embedding vectors for document text chunks in batches."""
        if not texts:
            return []

        bs = batch_size or getattr(settings, "EMBEDDING_BATCH_SIZE", settings.CHUNK_SIZE)

        # Filter and sanitize empty strings
        sanitized_texts = [t if t and t.strip() else " " for t in texts]

        logger.info(f"Generating embeddings for {len(sanitized_texts)} chunks (batch_size={bs}, dimension={self.dimension})")
        
        embeddings = self._model.encode(
            sanitized_texts,
            batch_size=bs,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        
        return embeddings.tolist()
