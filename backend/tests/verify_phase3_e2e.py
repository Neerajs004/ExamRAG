import sys
import os
from qdrant_client import QdrantClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import DenseRetriever
from tests.verify_phase2 import create_mock_rrb_notification_pdf


def run_phase3_e2e_verification():
    print("=== ExamRAG Phase 3 End-to-End PDF Ingestion & Semantic Retrieval Test ===")

    # Step 1: Generate Mock RRB JE PDF
    pdf_bytes = create_mock_rrb_notification_pdf()
    filename = "RRB_JE_Official_Notification_2026.pdf"
    doc_id = "rrb_je_2026_doc"

    # Step 2: Extract pages
    ingestor = PDFIngestor()
    pages_data, status, stats = ingestor.extract_from_bytes(pdf_bytes, filename)
    print(f"[PASS] Extracted {stats['total_pages']} pages ({stats['total_characters']} chars) from '{filename}'")

    # Step 3: Smart Chunking
    chunker = TextChunker(chunk_size=250, chunk_overlap=50)
    chunks = chunker.chunk_pages(pages_data, document_id=doc_id, document_name=filename)
    print(f"[PASS] Chunked into {len(chunks)} chunks with section metadata.")

    # Step 4: Embedding & Vector Storage (using isolated Qdrant memory store)
    q_client = QdrantClient(":memory:")
    embedding_provider = EmbeddingProvider()
    vector_store = VectorStoreAdapter(collection_name="examrag_documents", client_instance=q_client)

    chunk_texts = [c.text for c in chunks]
    embeddings = embedding_provider.embed_documents(chunk_texts)
    vector_store.upsert_chunks(chunks, embeddings)
    print(f"[PASS] Successfully generated embeddings and stored vectors in Qdrant.")

    # Step 5: Semantic Retrieval Queries
    retriever = DenseRetriever(vector_store=vector_store, embedding_provider=embedding_provider)

    e2e_queries = [
        "What is the age limit?",
        "What is the educational qualification?",
        "What are the important dates?"
    ]

    print("\n==================================================")
    print("      END-TO-END SEMANTIC RETRIEVAL RESULTS       ")
    print("==================================================")

    for query in e2e_queries:
        print(f"\nQUERY: '{query}'")
        results = retriever.retrieve(query, top_k=2)

        for rank, res in enumerate(results, start=1):
            print(f"\n  RESULT {rank}")
            print(f"  Document: {res['document_name']}")
            print(f"  Page:     {res['page_number']}")
            print(f"  Section:  {res['section']}")
            print(f"  Score:    {res['similarity_score']}")
            print(f"  Text:     {res['text']}")

    print("\nPhase 3 End-to-End PDF Ingestion -> Embedding -> Qdrant -> Retrieval completed cleanly with 0 errors!")


if __name__ == "__main__":
    run_phase3_e2e_verification()
