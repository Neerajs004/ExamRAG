from typing import Optional, List, Dict, Any
from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.services.container import shared_hybrid_retriever as hybrid_retriever

router = APIRouter(prefix="/retrieval", tags=["Retrieval Development"])


class RetrievalSearchRequest(BaseModel):
    """Dev search endpoint request payload."""
    query: str = Field(..., min_length=2, description="Search query string")
    top_k: Optional[int] = Field(5, description="Number of final results to return")
    document_id: Optional[str] = Field(None, description="Optional document filter")


class RetrievalSearchResult(BaseModel):
    """Structured retrieval search result item."""
    chunk_id: str
    document_id: str
    document_name: str
    page_number: int
    section: str
    text: str
    dense_score: Optional[float] = None
    bm25_score: Optional[float] = None
    rrf_score: Optional[float] = None
    rerank_score: Optional[float] = None


class RetrievalSearchResponse(BaseModel):
    """Response payload for development retrieval search endpoint."""
    query: str
    results: List[RetrievalSearchResult]
    metrics: Dict[str, Any]


@router.post("/search", response_model=RetrievalSearchResponse, summary="Development endpoint for testing hybrid retrieval & reranking")
async def dev_retrieval_search(request: RetrievalSearchRequest):
    """POST /api/retrieval/search - Development endpoint exposing hybrid search, RRF fusion, cross-encoder scores, and latency metrics."""
    filters = {"document_id": request.document_id} if request.document_id else None
    
    results, latency_metrics = hybrid_retriever.retrieve_with_latency(
        query=request.query,
        top_k=request.top_k or 5,
        filters=filters
    )
    
    search_results = [
        RetrievalSearchResult(
            chunk_id=r.get("chunk_id", ""),
            document_id=r.get("document_id", ""),
            document_name=r.get("document_name", ""),
            page_number=r.get("page_number", 1),
            section=r.get("section", "General"),
            text=r.get("text", ""),
            dense_score=r.get("dense_score"),
            bm25_score=r.get("bm25_score"),
            rrf_score=r.get("rrf_score"),
            rerank_score=r.get("rerank_score")
        )
        for r in results
    ]

    return RetrievalSearchResponse(
        query=request.query,
        results=search_results,
        metrics=latency_metrics
    )
