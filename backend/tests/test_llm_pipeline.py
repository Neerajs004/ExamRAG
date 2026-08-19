import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app.rag.llm import LLMProvider
from app.rag.prompt import build_rag_prompt, EXAMRAG_SYSTEM_PROMPT
from app.rag.pipeline import RAGPipeline
from app.rag.retriever import HybridRetriever, BM25Retriever, DenseRetriever
from app.rag.vector_store import VectorStoreAdapter
from app.rag.embeddings import EmbeddingProvider
from app.rag.reranker import MockReranker
from app.schemas.document import DocumentChunk, DocumentChunkMetadata


@pytest.fixture
def in_memory_vector_store():
    store = VectorStoreAdapter(in_memory=True)
    store.ensure_collection_exists(vector_size=384)
    return store


@pytest.fixture
def mock_llm_provider():
    return LLMProvider(provider="mock")


def test_system_prompt_constraints():
    """Verify system prompt enforces strict groundings and anti-hallucination rules."""
    assert "You are ExamRAG" in EXAMRAG_SYSTEM_PROMPT
    assert "ONLY the provided context" in EXAMRAG_SYSTEM_PROMPT
    assert "This question is irrelevant to the uploaded documents" in EXAMRAG_SYSTEM_PROMPT
    assert "Never fabricate page numbers" in EXAMRAG_SYSTEM_PROMPT


def test_prompt_construction_with_chunks():
    """Test build_rag_prompt incorporating source chunks and history."""
    chunks = [
        {
            "chunk_id": "c1",
            "document_name": "RRB_JE.pdf",
            "page_number": 2,
            "section": "3.1 AGE LIMIT",
            "text": "The minimum age is 18 years and maximum is 33 years."
        }
    ]
    history = [{"role": "user", "content": "Hello"}]
    prompt = build_rag_prompt("What is the age limit?", chunks, conversation_history=history)

    assert "RRB_JE.pdf" in prompt
    assert "Page=2" in prompt
    assert "18 years" in prompt
    assert "What is the age limit?" in prompt


def test_llm_provider_mock_response(mock_llm_provider):
    """Test Mock LLM provider synthesis and fallback handling."""
    chunks = [{
        "chunk_id": "c1",
        "document_name": "RRB.pdf",
        "page_number": 1,
        "section": "DATES",
        "text": "Online registration starts on 01.09.2026 for Junior Engineer."
    }]
    prompt = build_rag_prompt("When does registration start?", chunks)
    answer = mock_llm_provider.generate_answer(prompt, system_prompt=EXAMRAG_SYSTEM_PROMPT)

    assert "Based on the provided documents" in answer
    assert "01.09.2026" in answer


def test_hallucination_guardrail_trigger(in_memory_vector_store):
    """Test RAGPipeline returns fallback response when context is missing or irrelevant."""
    bm25 = BM25Retriever()
    dense = DenseRetriever(vector_store=in_memory_vector_store)
    hybrid = HybridRetriever(dense_retriever=dense, bm25_retriever=bm25, reranker=MockReranker())
    pipeline = RAGPipeline(retriever=hybrid, llm_provider=LLMProvider(provider="mock"))

    # Question on topic absent from index
    response = pipeline.answer_question("What is the eligibility for NASA Astronaut?")
    
    assert "This question is irrelevant" in response["answer"]
    assert response["sources"] == []


def test_structured_citation_format(in_memory_vector_store):
    """Test end-to-end pipeline citation formatting."""
    bm25 = BM25Retriever()
    chunk = DocumentChunk(
        chunk_id="chunk_age",
        text="The lower and upper age limit shall be 18 to 33 years as on 01.01.2026.",
        metadata=DocumentChunkMetadata(
            document_id="doc_123", document_name="RRB_Notification.pdf", page_number=5, chunk_id="chunk_age", section="3.1 AGE LIMIT"
        )
    )
    bm25.index_chunks([chunk])

    # Insert vector into in-memory vector store as well
    emb_provider = EmbeddingProvider()
    vec = emb_provider.embed_text(chunk.text)
    in_memory_vector_store.upsert_chunks([chunk], [vec])

    dense = DenseRetriever(vector_store=in_memory_vector_store, embedding_provider=emb_provider)
    hybrid = HybridRetriever(dense_retriever=dense, bm25_retriever=bm25, reranker=MockReranker())
    pipeline = RAGPipeline(retriever=hybrid, llm_provider=LLMProvider(provider="mock"))

    response = pipeline.answer_question("What is the age limit?")

    assert "sources" in response
    assert len(response["sources"]) >= 1
    src = response["sources"][0]
    assert src["document_name"] == "RRB_Notification.pdf"
    assert src["page_number"] == 5
    assert src["chunk_id"] == "chunk_age"
    assert src["section"] == "3.1 AGE LIMIT"
