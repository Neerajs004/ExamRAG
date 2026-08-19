import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app.rag.retriever import BM25Retriever, ReciprocalRankFusion, HybridRetriever
from app.rag.reranker import MockReranker
from app.schemas.document import DocumentChunk, DocumentChunkMetadata


@pytest.fixture
def sample_test_chunks():
    return [
        DocumentChunk(
            chunk_id="chunk_a",
            text="The maximum age limit is 33 years as on 01.01.2026.",
            metadata=DocumentChunkMetadata(
                document_id="doc_1", document_name="Doc.pdf", page_number=1, chunk_id="chunk_a", section="AGE"
            )
        ),
        DocumentChunk(
            chunk_id="chunk_b",
            text="The candidate must possess a three-year diploma in Engineering.",
            metadata=DocumentChunkMetadata(
                document_id="doc_1", document_name="Doc.pdf", page_number=2, chunk_id="chunk_b", section="QUALIFICATION"
            )
        ),
        DocumentChunk(
            chunk_id="chunk_c",
            text="The application fee is ₹500 for general candidates and ₹250 for SC/ST.",
            metadata=DocumentChunkMetadata(
                document_id="doc_1", document_name="Doc.pdf", page_number=3, chunk_id="chunk_c", section="FEE"
            )
        ),
        DocumentChunk(
            chunk_id="chunk_d",
            text="CEN 03/2026 was issued by the Railway Recruitment Boards for Level-6 posts.",
            metadata=DocumentChunkMetadata(
                document_id="doc_2", document_name="CEN.pdf", page_number=1, chunk_id="chunk_d", section="NOTICE"
            )
        )
    ]


def test_bm25_exact_term_search(sample_test_chunks):
    """Test BM25 keyword retrieval for exact numbers, codes, dates, and currency symbols."""
    bm25 = BM25Retriever()
    bm25.index_chunks(sample_test_chunks)

    # Search exact CEN code
    results_cen = bm25.retrieve("CEN 03/2026")
    assert len(results_cen) >= 1
    assert results_cen[0]["chunk_id"] == "chunk_d"

    # Search exact fee
    results_fee = bm25.retrieve("500")
    assert len(results_fee) >= 1
    assert results_fee[0]["chunk_id"] == "chunk_c"

    # Search exact date
    results_date = bm25.retrieve("01.09.2026")
    assert len(results_date) >= 1
    assert results_date[0]["chunk_id"] == "chunk_a"


def test_bm25_index_management(sample_test_chunks):
    """Test updating and removing document chunks from BM25 index."""
    bm25 = BM25Retriever()
    bm25.index_chunks(sample_test_chunks)

    # Initial check
    assert len(bm25.retrieve("CEN")) == 1

    # Remove doc_2
    bm25.remove_document_chunks("doc_2")
    assert len(bm25.retrieve("CEN")) == 0
    assert len(bm25.retrieve("fee")) == 1


def test_reciprocal_rank_fusion_scoring():
    """Test RRF fusion logic: candidate in both lists receives higher score than single-list candidates."""
    dense_res = [
        {"chunk_id": "c1", "dense_score": 0.9, "text": "Age limit is 33 years"},
        {"chunk_id": "c2", "dense_score": 0.8, "text": "Diploma required"}
    ]
    bm25_res = [
        {"chunk_id": "c3", "bm25_score": 5.2, "text": "Fee is 500"},
        {"chunk_id": "c1", "bm25_score": 4.1, "text": "Age limit is 33 years"}
    ]

    fused = ReciprocalRankFusion.fuse(dense_res, bm25_res, rrf_k=60, top_k=5)

    assert len(fused) == 3
    # c1 appeared in rank 1 (dense) and rank 2 (bm25) -> should be top ranked!
    assert fused[0]["chunk_id"] == "c1"
    assert "dense_score" in fused[0]
    assert "bm25_score" in fused[0]
    assert "rrf_score" in fused[0]
    assert fused[0]["rrf_score"] > fused[1]["rrf_score"]


def test_mock_reranker():
    """Test reranking order and score assignment using fast mock reranker."""
    candidates = [
        {"chunk_id": "c1", "text": "The exam date is November 2026."},
        {"chunk_id": "c2", "text": "The age limit is 18 to 33 years."}
    ]
    reranker = MockReranker()
    reranked = reranker.rerank("What is the age limit?", candidates, top_k=2)

    assert len(reranked) == 2
    assert reranked[0]["chunk_id"] == "c2"
    assert "rerank_score" in reranked[0]
