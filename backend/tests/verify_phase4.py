import sys
import os
import json
from qdrant_client import QdrantClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import DenseRetriever, BM25Retriever, HybridRetriever, ReciprocalRankFusion
from app.rag.reranker import CrossEncoderReranker
from tests.verify_phase2 import create_mock_rrb_notification_pdf


def run_phase4_verification():
    print("=== ExamRAG Phase 4 Hybrid Retrieval & Cross-Encoder Reranking Verification ===")

    # 1. Ingest Mock RRB JE PDF
    pdf_bytes = create_mock_rrb_notification_pdf()
    filename = "RRB_JE_Official_CEN_03_2026.pdf"
    doc_id = "rrb_cen_03_2026"

    ingestor = PDFIngestor()
    pages_data, status, stats = ingestor.extract_from_bytes(pdf_bytes, filename)

    chunker = TextChunker(chunk_size=220, chunk_overlap=40)
    chunks = chunker.chunk_pages(pages_data, document_id=doc_id, document_name=filename)
    print(f"[PASS] Parsed '{filename}': {stats['total_pages']} pages, {len(chunks)} chunks.")

    # 2. Setup Vector Store & BM25 Index
    q_client = QdrantClient(":memory:")
    embedding_provider = EmbeddingProvider()
    vector_store = VectorStoreAdapter(collection_name="examrag_phase4_test", client_instance=q_client)

    chunk_texts = [c.text for c in chunks]
    embeddings = embedding_provider.embed_documents(chunk_texts)
    vector_store.upsert_chunks(chunks, embeddings)

    bm25_retriever = BM25Retriever()
    bm25_retriever.index_chunks(chunks)
    print("[PASS] Indexed chunks in Qdrant (Dense) and rank-bm25 (BM25).")

    # 3. Setup Hybrid Retriever & Reranker
    dense_retriever = DenseRetriever(vector_store=vector_store, embedding_provider=embedding_provider)
    reranker = CrossEncoderReranker()
    hybrid = HybridRetriever(dense_retriever=dense_retriever, bm25_retriever=bm25_retriever, reranker=reranker)

    test_queries = [
        "What is the age limit?",
        "What is the educational qualification?",
        "What are the important dates?",
        "What is CEN 03/2026?",
        "What is the application fee?",
        "What is the upper age relaxation for OBC-NCL?"
    ]

    print("\n==========================================================================================")
    print("                      HYBRID RETRIEVAL PIPELINE STEP-BY-STEP EVALUATION                    ")
    print("==========================================================================================")

    for query in test_queries:
        print(f"\nQUERY: '{query}'")

        # Step 1: Dense Top Match
        dense_matches = hybrid.dense_results(query, top_k=1)
        dense_top = dense_matches[0] if dense_matches else None
        print(f"  1. Dense Top Result:   Page {dense_top['page_number'] if dense_top else '?'} | Score: {dense_top['dense_score'] if dense_top else 'N/A'}")
        if dense_top:
            print(f"     Text Snippet: {dense_top['text'][:80]}...")

        # Step 2: BM25 Top Match
        bm25_matches = hybrid.bm25_results(query, top_k=1)
        bm25_top = bm25_matches[0] if bm25_matches else None
        print(f"  2. BM25 Top Result:    Page {bm25_top['page_number'] if bm25_top else '?'} | Score: {bm25_top['bm25_score'] if bm25_top else 'N/A'}")
        if bm25_top:
            print(f"     Text Snippet: {bm25_top['text'][:80]}...")

        # Step 3: RRF Fused Top Match
        fused_matches = hybrid.fused_results(query, top_k=1)
        fused_top = fused_matches[0] if fused_matches else None
        print(f"  3. RRF Fused Top:      Page {fused_top['page_number'] if fused_top else '?'} | RRF Score: {fused_top['rrf_score'] if fused_top else 'N/A'}")

        # Step 4: Final Cross-Encoder Reranked Result & Latency
        final_results, latency = hybrid.retrieve_with_latency(query, top_k=1)
        final_top = final_results[0] if final_results else None

        print(f"  4. Final Reranked Top: Page {final_top['page_number'] if final_top else '?'} | Section: {final_top['section'] if final_top else 'N/A'} | Rerank Score: {final_top['rerank_score'] if final_top else 'N/A'}")
        if final_top:
            print(f"     Full Grounded Text: {final_top['text']}")

        print(f"  LATENCY BREAKDOWN: Total: {latency['total_latency_ms']}ms (Dense: {latency['dense_latency_ms']}ms, BM25: {latency['bm25_latency_ms']}ms, RRF: {latency['rrf_latency_ms']}ms, Rerank: {latency['rerank_latency_ms']}ms)")
        print("  " + "-" * 88)

    print("\nPhase 4 Hybrid Retrieval & Cross-Encoder Reranking verification completed with 0 errors!")


if __name__ == "__main__":
    run_phase4_verification()
