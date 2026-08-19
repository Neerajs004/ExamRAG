import sys
import os
import json
from qdrant_client import QdrantClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import DenseRetriever
from app.schemas.document import DocumentChunk, DocumentChunkMetadata


def run_phase3_verification():
    print("=== ExamRAG Phase 3 Semantic Embedding & Vector Search Verification ===")

    # 1. Initialize Embedding Provider
    embedding_provider = EmbeddingProvider()
    dim = embedding_provider.get_dimension()
    print(f"[PASS] Embedding Provider Initialized:")
    print(f"       - Model:     {embedding_provider.model_name}")
    print(f"       - Dimension: {dim}")
    assert dim == 384, f"Expected dimension 384, got {dim}"

    # 2. Initialize Qdrant Vector Store (In-Memory for standalone verification)
    qdrant_client = QdrantClient(":memory:")
    vector_store = VectorStoreAdapter(collection_name="examrag_phase3_test", client_instance=qdrant_client)
    vector_store.ensure_collection_exists(vector_size=dim)
    print(f"[PASS] Qdrant Collection Created: 'examrag_phase3_test'")

    # 3. Create Sample Chunks
    sample_chunks = [
        DocumentChunk(
            chunk_id="chunk_a",
            text="The minimum age for the examination is 18 years and maximum age limit is 33 years.",
            metadata=DocumentChunkMetadata(
                document_id="doc_001",
                document_name="RRB_Notification.pdf",
                page_number=3,
                chunk_id="chunk_a",
                source_type="pdf",
                section="3.1 AGE LIMIT"
            )
        ),
        DocumentChunk(
            chunk_id="chunk_b",
            text="Candidates must possess a diploma or degree in engineering from a recognized university.",
            metadata=DocumentChunkMetadata(
                document_id="doc_001",
                document_name="RRB_Notification.pdf",
                page_number=5,
                chunk_id="chunk_b",
                source_type="pdf",
                section="3.2 EDUCATIONAL QUALIFICATION"
            )
        ),
        DocumentChunk(
            chunk_id="chunk_c",
            text="The application fee must be paid online through net banking, debit card, or UPI.",
            metadata=DocumentChunkMetadata(
                document_id="doc_001",
                document_name="RRB_Notification.pdf",
                page_number=8,
                chunk_id="chunk_c",
                source_type="pdf",
                section="4. APPLICATION FEE"
            )
        )
    ]

    # 4. Generate Embeddings & Upsert to Qdrant
    chunk_texts = [c.text for c in sample_chunks]
    embeddings = embedding_provider.embed_documents(chunk_texts)
    vector_store.upsert_chunks(sample_chunks, embeddings)
    print(f"[PASS] Inserted {len(sample_chunks)} vectors into Qdrant store.")

    # 5. Execute Semantic Search Queries
    retriever = DenseRetriever(vector_store=vector_store, embedding_provider=embedding_provider)

    test_queries = [
        ("What is the minimum age?", "chunk_a"),
        ("What educational qualification is required?", "chunk_b"),
        ("How should the application fee be paid?", "chunk_c")
    ]

    print("\n--- SEMANTIC SEARCH QUERY EVALUATION ---")
    for query, expected_chunk_id in test_queries:
        results = retriever.retrieve(query, top_k=3)
        top_match = results[0]
        print(f"\nQuery:          '{query}'")
        print(f"Top Match ID:   {top_match['chunk_id']} (Expected: {expected_chunk_id})")
        print(f"Score:          {top_match['similarity_score']}")
        print(f"Document/Page:  {top_match['document_name']} (Page {top_match['page_number']})")
        print(f"Section:        {top_match['section']}")
        print(f"Text Snippet:   {top_match['text']}")

        assert top_match["chunk_id"] == expected_chunk_id, f"Ranking error: expected {expected_chunk_id}, got {top_match['chunk_id']}"
        print(f"[PASS] Correct top ranking for query '{query}'")

    print("\nPhase 3 semantic embedding & vector search verification completed cleanly with 0 errors!")


if __name__ == "__main__":
    run_phase3_verification()
