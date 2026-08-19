import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from qdrant_client import QdrantClient
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import DenseRetriever
from app.schemas.document import DocumentChunk, DocumentChunkMetadata


@pytest.fixture
def in_memory_vector_store():
    """Fixture providing an isolated in-memory Qdrant VectorStoreAdapter."""
    client = QdrantClient(":memory:")
    adapter = VectorStoreAdapter(collection_name="test_collection", client_instance=client)
    adapter.ensure_collection_exists(vector_size=384)
    return adapter


@pytest.fixture
def embedding_provider():
    """Fixture providing shared EmbeddingProvider instance."""
    return EmbeddingProvider()


def test_embedding_model_init_and_dimension(embedding_provider):
    """Test embedding model initialization and dimension (384 for all-MiniLM-L6-v2)."""
    assert embedding_provider is not None
    dim = embedding_provider.get_dimension()
    assert dim == 384


def test_single_and_batch_embeddings(embedding_provider):
    """Test single text embedding and batch document embeddings."""
    text = "What is the age limit for RRB Junior Engineer?"
    vec = embedding_provider.embed_text(text)
    assert isinstance(vec, list)
    assert len(vec) == 384

    batch = [
        "1. IMPORTANT DATES: Application starts 01.09.2026.",
        "2. ELIGIBILITY: Age limit 18 to 33 years.",
        "3. APPLICATION FEE: Rs 500 for general category."
    ]
    batch_vecs = embedding_provider.embed_documents(batch, batch_size=2)
    assert len(batch_vecs) == 3
    assert all(len(v) == 384 for v in batch_vecs)


def test_empty_text_embedding_handling(embedding_provider):
    """Test empty string and whitespace embedding safety."""
    empty_vec = embedding_provider.embed_text("")
    assert len(empty_vec) == 384
    assert all(v == 0.0 for v in empty_vec)

    whitespace_vec = embedding_provider.embed_text("   ")
    assert len(whitespace_vec) == 384


def test_qdrant_collection_creation(in_memory_vector_store):
    """Test Qdrant collection creation in memory."""
    assert in_memory_vector_store.collection_exists() is True


def test_vector_insertion_and_payload_preservation(in_memory_vector_store, embedding_provider):
    """Test upserting vectors with document metadata payload into Qdrant."""
    chunk = DocumentChunk(
        chunk_id="chunk_001",
        text="The minimum educational qualification is a 3-year Diploma in Engineering.",
        metadata=DocumentChunkMetadata(
            document_id="doc_abc",
            document_name="RRB_JE_Syllabus.pdf",
            page_number=4,
            chunk_id="chunk_001",
            source_type="pdf",
            section="3. EDUCATIONAL QUALIFICATION"
        )
    )

    vec = embedding_provider.embed_text(chunk.text)
    in_memory_vector_store.upsert_chunks([chunk], [vec])

    # Perform similarity search to retrieve payload
    matches = in_memory_vector_store.search_similar(vec, top_k=1)
    assert len(matches) == 1
    m = matches[0]
    assert m["chunk_id"] == "chunk_001"
    assert m["document_id"] == "doc_abc"
    assert m["document_name"] == "RRB_JE_Syllabus.pdf"
    assert m["page_number"] == 4
    assert m["section"] == "3. EDUCATIONAL QUALIFICATION"
    assert "Diploma in Engineering" in m["text"]
    assert m["similarity_score"] > 0.8


def test_semantic_search_ranking(in_memory_vector_store, embedding_provider):
    """Test semantic search correctly ranks the most relevant chunk highest."""
    chunks = [
        DocumentChunk(
            chunk_id="c_age",
            text="The minimum age limit for candidates is 18 years and maximum age is 33 years.",
            metadata=DocumentChunkMetadata(
                document_id="d1", document_name="Doc.pdf", page_number=1, chunk_id="c_age", section="AGE"
            )
        ),
        DocumentChunk(
            chunk_id="c_fee",
            text="The application fee of Rs 500 must be paid online through netbanking or UPI.",
            metadata=DocumentChunkMetadata(
                document_id="d1", document_name="Doc.pdf", page_number=2, chunk_id="c_fee", section="FEE"
            )
        )
    ]

    embeddings = embedding_provider.embed_documents([c.text for c in chunks])
    in_memory_vector_store.upsert_chunks(chunks, embeddings)

    # Query for age limit
    query_vec = embedding_provider.embed_text("What is the age requirement?")
    results = in_memory_vector_store.search_similar(query_vec, top_k=2)

    assert len(results) == 2
    assert results[0]["chunk_id"] == "c_age"
    assert results[0]["similarity_score"] > results[1]["similarity_score"]


def test_retriever_output_format(in_memory_vector_store, embedding_provider):
    """Test DenseRetriever interface and return structure."""
    chunk = DocumentChunk(
        chunk_id="c_test",
        text="The exam pattern consists of CBT-1 and CBT-2 objective tests.",
        metadata=DocumentChunkMetadata(
            document_id="d_test", document_name="Test.pdf", page_number=5, chunk_id="c_test", section="PATTERN"
        )
    )
    embeddings = embedding_provider.embed_documents([chunk.text])
    in_memory_vector_store.upsert_chunks([chunk], embeddings)

    retriever = DenseRetriever(vector_store=in_memory_vector_store, embedding_provider=embedding_provider)
    results = retriever.retrieve("What is the exam pattern?", top_k=5)

    assert len(results) >= 1
    first = results[0]
    for key in ["chunk_id", "document_id", "document_name", "page_number", "section", "text", "dense_score"]:
        assert key in first
