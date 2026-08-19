import os
import time
import re
from typing import List, Dict, Any
from sentence_transformers import CrossEncoder
from app.config import settings
from app.core.logging import logger

_CROSS_ENCODER_INSTANCE = None


def get_cross_encoder_model() -> CrossEncoder:
    """Singleton loader for CrossEncoder reranker model."""
    global _CROSS_ENCODER_INSTANCE
    if _CROSS_ENCODER_INSTANCE is None:
        model_name = getattr(settings, "RERANKER_MODEL_NAME", "cross-encoder/ms-marco-MiniLM-L-6-v2")
        logger.info(f"Loading CrossEncoder reranker model: '{model_name}'...")
        _CROSS_ENCODER_INSTANCE = CrossEncoder(model_name)
        logger.info(f"CrossEncoder model '{model_name}' loaded successfully.")
    return _CROSS_ENCODER_INSTANCE


class CrossEncoderReranker:
    """Configurable Cross-Encoder reranker evaluating query and candidate pairs."""

    def __init__(self, model_name: str = None, enabled: bool = True):
        self.enabled = enabled if getattr(settings, "RERANKER_ENABLED", True) else False
        self.model_name = model_name or getattr(settings, "RERANKER_MODEL_NAME", "cross-encoder/ms-marco-MiniLM-L-6-v2")
        self._model = None

    def _get_model(self) -> CrossEncoder:
        if self._model is None:
            self._model = get_cross_encoder_model()
        return self._model

    def rerank(
        self,
        query: str,
        candidate_chunks: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Rerank candidate chunks using cross-encoder relevance scoring.
        
        Args:
            query: User's search query string
            candidate_chunks: Fused candidate dictionaries containing text and scores
            top_k: Number of final reranked chunks to return
            
        Returns:
            List of candidate dictionaries ordered by rerank_score descending.
        """
        if not candidate_chunks:
            return []

        if not self.enabled:
            logger.info("Reranker is disabled in settings; returning candidates in current order.")
            return candidate_chunks[:top_k]

        start_time = time.perf_counter()
        
        # Prepare (query, chunk_text) pairs
        pairs = [(query, chunk.get("text", "")) for chunk in candidate_chunks]
        
        try:
            model = self._get_model()
            scores = model.predict(pairs)
            
            # Attach rerank_score to candidate dict copies
            reranked = []
            for chunk, score in zip(candidate_chunks, scores):
                chunk_copy = dict(chunk)
                chunk_copy["rerank_score"] = round(float(score), 4)
                reranked.append(chunk_copy)

            # Sort by rerank score descending
            reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
            
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            logger.info(f"Reranked {len(candidate_chunks)} candidates in {elapsed_ms}ms (returned top {top_k})")
            
            return reranked[:top_k]
        except Exception as e:
            logger.error(f"CrossEncoder reranking failed: {e}. Falling back to un-reranked candidates.")
            return candidate_chunks[:top_k]


class MockReranker:
    """Fast mock reranker for unit testing without downloading models."""

    def rerank(self, query: str, candidate_chunks: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        stopwords = {"what", "is", "the", "how", "where", "when", "for", "are"}
        query_words = [w for w in re.findall(r"\w+", query.lower()) if w not in stopwords]
        
        reranked = []
        for idx, chunk in enumerate(candidate_chunks):
            chunk_copy = dict(chunk)
            text = chunk.get("text", "").lower()
            matches = sum(1 for w in query_words if w in text)
            score = 1.0 + (matches * 2.0) - (idx * 0.05)
            chunk_copy["rerank_score"] = round(score, 4)
            reranked.append(chunk_copy)
        reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
        return reranked[:top_k]
