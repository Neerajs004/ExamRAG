import re
import time
from typing import List, Dict, Any, Optional, Tuple
from rank_bm25 import BM25Okapi
from app.config import settings
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.reranker import CrossEncoderReranker
from app.schemas.document import DocumentChunk
from app.core.logging import logger


def tokenize_text(text: str) -> List[str]:
    """Tokenize text string into lowercase alphanumeric tokens for BM25 indexing."""
    if not text:
        return []
    return re.findall(r"\b\w+\b", text.lower())


class BM25Retriever:
    """Keyword retriever using rank-bm25 BM25Okapi algorithm."""

    def __init__(self):
        self._chunks: List[Dict[str, Any]] = []
        self._corpus_tokens: List[List[str]] = []
        self._bm25: Optional[BM25Okapi] = None

    def index_chunks(self, chunks: List[DocumentChunk]):
        """Rebuild BM25 index from document chunks."""
        self._chunks = []
        self._corpus_tokens = []
        
        for c in chunks:
            text = c.text
            meta = c.metadata
            chunk_dict = {
                "chunk_id": c.chunk_id,
                "document_id": meta.document_id,
                "document_name": meta.document_name,
                "page_number": meta.page_number,
                "source_type": meta.source_type,
                "section": meta.section or "General",
                "text": text
            }
            self._chunks.append(chunk_dict)
            self._corpus_tokens.append(tokenize_text(text))

        if self._corpus_tokens:
            self._bm25 = BM25Okapi(self._corpus_tokens)
            logger.info(f"BM25 index built with {len(self._chunks)} chunks.")
        else:
            self._bm25 = None

    def add_chunks(self, chunks: List[DocumentChunk]):
        """Add new chunks to the in-memory collection and update BM25 index."""
        current_existing = {c["chunk_id"]: c for c in self._chunks}
        for c in chunks:
            meta = c.metadata
            current_existing[c.chunk_id] = {
                "chunk_id": c.chunk_id,
                "document_id": meta.document_id,
                "document_name": meta.document_name,
                "page_number": meta.page_number,
                "source_type": meta.source_type,
                "section": meta.section or "General",
                "text": c.text
            }
        
        self._chunks = list(current_existing.values())
        self._corpus_tokens = [tokenize_text(c["text"]) for c in self._chunks]
        if self._corpus_tokens:
            self._bm25 = BM25Okapi(self._corpus_tokens)

    def remove_document_chunks(self, document_id: str):
        """Remove document chunks from BM25 index."""
        self._chunks = [c for c in self._chunks if c["document_id"] != document_id]
        self._corpus_tokens = [tokenize_text(c["text"]) for c in self._chunks]
        if self._corpus_tokens:
            self._bm25 = BM25Okapi(self._corpus_tokens)
        else:
            self._bm25 = None

    def retrieve(self, query: str, top_k: int = 10, filters: Optional[dict] = None) -> List[Dict[str, Any]]:
        """Execute BM25 keyword search for query."""
        if not self._bm25 or not self._chunks:
            return []

        tokens = tokenize_text(query)
        if not tokens:
            return []

        scores = self._bm25.get_scores(tokens)
        
        # Zip chunks with scores
        scored_chunks = []
        doc_filter = filters.get("document_id") if filters else None
        
        for chunk, score in zip(self._chunks, scores):
            if score <= 0.0:
                continue
            if doc_filter and chunk["document_id"] != doc_filter:
                continue
            
            chunk_copy = dict(chunk)
            chunk_copy["bm25_score"] = round(float(score), 4)
            scored_chunks.append(chunk_copy)

        scored_chunks.sort(key=lambda x: x["bm25_score"], reverse=True)
        return scored_chunks[:top_k]


class DenseRetriever:
    """Dense vector retriever converting queries to embeddings and fetching matches from Qdrant."""

    def __init__(self, vector_store: VectorStoreAdapter = None, embedding_provider: EmbeddingProvider = None):
        self.embedding_provider = embedding_provider or EmbeddingProvider()
        self.vector_store = vector_store or VectorStoreAdapter()

    def retrieve(self, query: str, top_k: int = 10, filters: Optional[dict] = None) -> List[Dict[str, Any]]:
        if not query or not query.strip():
            return []

        query_vector = self.embedding_provider.embed_text(query)
        matches = self.vector_store.search_similar(query_vector, top_k=top_k, filters=filters)
        
        for m in matches:
            m["dense_score"] = m.pop("similarity_score", 0.0)

        return matches


class ReciprocalRankFusion:
    """Reciprocal Rank Fusion (RRF) algorithm for combining multiple rank lists."""

    @staticmethod
    def fuse(
        dense_results: List[Dict[str, Any]],
        bm25_results: List[Dict[str, Any]],
        rrf_k: int = 60,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """Combine dense and BM25 search rankings using RRF formula: RRF(d) = sum(1 / (k + rank(d)))."""
        fused_scores: Dict[str, float] = {}
        chunks_map: Dict[str, Dict[str, Any]] = {}

        # Process dense results
        for rank, item in enumerate(dense_results, start=1):
            cid = item["chunk_id"]
            if cid not in chunks_map:
                chunks_map[cid] = dict(item)
                chunks_map[cid].setdefault("bm25_score", 0.0)
            else:
                chunks_map[cid]["dense_score"] = item.get("dense_score", 0.0)
            
            fused_scores[cid] = fused_scores.get(cid, 0.0) + (1.0 / (rrf_k + rank))

        # Process BM25 results
        for rank, item in enumerate(bm25_results, start=1):
            cid = item["chunk_id"]
            if cid not in chunks_map:
                chunks_map[cid] = dict(item)
                chunks_map[cid].setdefault("dense_score", 0.0)
            else:
                chunks_map[cid]["bm25_score"] = item.get("bm25_score", 0.0)
            
            fused_scores[cid] = fused_scores.get(cid, 0.0) + (1.0 / (rrf_k + rank))

        # Build final fused candidate list
        fused_candidates = []
        for cid, rrf_score in fused_scores.items():
            candidate = chunks_map[cid]
            candidate["rrf_score"] = round(rrf_score, 6)
            candidate.setdefault("rerank_score", None)
            fused_candidates.append(candidate)

        # Sort by RRF score descending
        fused_candidates.sort(key=lambda x: x["rrf_score"], reverse=True)
        return fused_candidates[:top_k]


class HybridRetriever:
    """Full hybrid retrieval pipeline: Dense + BM25 -> RRF Fusion -> Cross-Encoder Reranker."""

    def __init__(
        self,
        dense_retriever: DenseRetriever = None,
        bm25_retriever: BM25Retriever = None,
        reranker: CrossEncoderReranker = None
    ):
        self.dense_retriever = dense_retriever or DenseRetriever()
        self.bm25_retriever = bm25_retriever or BM25Retriever()
        self.reranker = reranker or CrossEncoderReranker()

    def dense_results(self, query: str, top_k: int = 10, filters: Optional[dict] = None) -> List[Dict[str, Any]]:
        return self.dense_retriever.retrieve(query, top_k=top_k, filters=filters)

    def bm25_results(self, query: str, top_k: int = 10, filters: Optional[dict] = None) -> List[Dict[str, Any]]:
        return self.bm25_retriever.retrieve(query, top_k=top_k, filters=filters)

    def fused_results(self, query: str, top_k: int = 10, filters: Optional[dict] = None) -> List[Dict[str, Any]]:
        dense = self.dense_results(query, top_k=top_k, filters=filters)
        bm25 = self.bm25_results(query, top_k=top_k, filters=filters)
        return ReciprocalRankFusion.fuse(dense, bm25, rrf_k=60, top_k=top_k)

    def reranked_results(self, query: str, candidate_chunks: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        return self.reranker.rerank(query, candidate_chunks, top_k=top_k)

    def retrieve_with_latency(self, query: str, top_k: int = 5, filters: Optional[dict] = None) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Run complete hybrid retrieval pipeline with precise latency tracking."""
        start_total = time.perf_counter()

        dense_k = getattr(settings, "DENSE_TOP_K", 10)
        bm25_k = getattr(settings, "BM25_TOP_K", 10)
        rrf_k = getattr(settings, "RRF_K", 60)
        rerank_k = getattr(settings, "FINAL_TOP_K", top_k or 5)

        # 1. Dense retrieval
        t0 = time.perf_counter()
        dense_candidates = self.dense_results(query, top_k=dense_k, filters=filters)
        t_dense_ms = round((time.perf_counter() - t0) * 1000, 2)

        # 2. BM25 retrieval
        t0 = time.perf_counter()
        bm25_candidates = self.bm25_results(query, top_k=bm25_k, filters=filters)
        t_bm25_ms = round((time.perf_counter() - t0) * 1000, 2)

        # 3. Reciprocal Rank Fusion
        t0 = time.perf_counter()
        fused_candidates = ReciprocalRankFusion.fuse(dense_candidates, bm25_candidates, rrf_k=rrf_k, top_k=10)
        t_rrf_ms = round((time.perf_counter() - t0) * 1000, 2)

        # 4. Cross-Encoder Reranking
        t0 = time.perf_counter()
        final_results = self.reranker.rerank(query, fused_candidates, top_k=rerank_k)
        t_rerank_ms = round((time.perf_counter() - t0) * 1000, 2)

        t_total_ms = round((time.perf_counter() - start_total) * 1000, 2)

        latency_metrics = {
            "dense_latency_ms": t_dense_ms,
            "bm25_latency_ms": t_bm25_ms,
            "rrf_latency_ms": t_rrf_ms,
            "rerank_latency_ms": t_rerank_ms,
            "total_latency_ms": t_total_ms,
            "dense_candidate_count": len(dense_candidates),
            "bm25_candidate_count": len(bm25_candidates),
            "fused_candidate_count": len(fused_candidates),
            "final_candidate_count": len(final_results)
        }

        logger.info(
            f"Hybrid retrieval finished for '{query}': {len(final_results)} results in {t_total_ms}ms "
            f"(dense={t_dense_ms}ms, bm25={t_bm25_ms}ms, rrf={t_rrf_ms}ms, rerank={t_rerank_ms}ms)"
        )

        return final_results, latency_metrics

    def retrieve(self, query: str, top_k: int = 5, filters: Optional[dict] = None) -> List[Dict[str, Any]]:
        """Main retrieve interface running full Dense + BM25 -> RRF -> Reranker pipeline."""
        results, _ = self.retrieve_with_latency(query, top_k=top_k, filters=filters)
        return results
