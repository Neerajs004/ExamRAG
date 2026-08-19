import sys
import os
import json
from qdrant_client import QdrantClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app
from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import DenseRetriever, BM25Retriever, HybridRetriever
from app.rag.reranker import CrossEncoderReranker
from app.rag.llm import LLMProvider
from app.rag.pipeline import RAGPipeline
from app.services.chat_service import ChatService
from app.schemas.chat import ChatRequest
from tests.verify_phase2 import create_mock_rrb_notification_pdf


def run_phase5_verification():
    print("=== ExamRAG Phase 5 Grounded RAG Generation & Citation Verification ===")

    # 1. Ingest Mock RRB JE PDF Document
    pdf_bytes = create_mock_rrb_notification_pdf()
    filename = "RRB_JE_Official_Notification_2026.pdf"
    doc_id = "rrb_je_2026_cen"

    ingestor = PDFIngestor()
    pages_data, status, stats = ingestor.extract_from_bytes(pdf_bytes, filename)

    chunker = TextChunker(chunk_size=250, chunk_overlap=50)
    chunks = chunker.chunk_pages(pages_data, document_id=doc_id, document_name=filename)
    print(f"[PASS] Ingested '{filename}': {stats['total_pages']} pages, {len(chunks)} chunks.")

    # 2. Setup Vector Store & BM25 Index
    q_client = QdrantClient(":memory:")
    embedding_provider = EmbeddingProvider()
    vector_store = VectorStoreAdapter(collection_name="examrag_phase5_test", client_instance=q_client)

    chunk_texts = [c.text for c in chunks]
    embeddings = embedding_provider.embed_documents(chunk_texts)
    vector_store.upsert_chunks(chunks, embeddings)

    bm25_retriever = BM25Retriever()
    bm25_retriever.index_chunks(chunks)
    print("[PASS] Indexed chunks in Qdrant (Dense) and rank-bm25 (BM25).")

    # 3. Setup RAG Pipeline & Chat Service
    dense_retriever = DenseRetriever(vector_store=vector_store, embedding_provider=embedding_provider)
    reranker = CrossEncoderReranker()
    hybrid_retriever = HybridRetriever(dense_retriever=dense_retriever, bm25_retriever=bm25_retriever, reranker=reranker)
    
    llm_provider = LLMProvider(provider="mock")
    pipeline = RAGPipeline(retriever=hybrid_retriever, llm_provider=llm_provider)
    chat_service = ChatService(rag_pipeline=pipeline)

    # 4. Execute Grounded QA Benchmarks
    qa_tests = [
        "What is the age limit for RRB JE?",
        "What is the educational qualification?",
        "What is the application fee?",
        "What is the eligibility for NASA Space Pilot?"  # Absent question -> should trigger guardrail
    ]

    print("\n==========================================================================================")
    print("                      GROUNDED RAG GENERATION & CITATIONS REPORT                          ")
    print("==========================================================================================")

    for query in qa_tests:
        print(f"\nQUESTION: '{query}'")
        output = pipeline.answer_question(question=query, conversation_id="verify_phase5_conv")

        print(f"ANSWER:\n  {output['answer']}")
        print("CITATIONS:")
        if output["sources"]:
            for src in output["sources"]:
                print(f"  - Document: {src['document_name']} | Page: {src['page_number']} | Section: {src['section']} | ChunkID: {src['chunk_id']}")
        else:
            print("  - [No sources cited - Guardrail active]")
        print("-" * 88)

        if "NASA" in query:
            assert output["answer"] == RAGPipeline.INSUFFICIENT_INFO_MSG, "Guardrail failed for absent question!"
            assert len(output["sources"]) == 0, "Citations present for ungrounded question!"
            print("[PASS] Anti-hallucination guardrail active for ungrounded query.")
        else:
            assert len(output["sources"]) > 0, "Sources missing for valid grounded query!"
            print("[PASS] Grounded answer generated with source citations.")

    # 5. Test Chat API Endpoint via FastAPI TestClient
    print("\n--- FASTAPI CHAT ENDPOINT POST /api/chat & CONVERSATION HISTORY ---")
    client = TestClient(app)
    
    # Overwrite global chat_service in FastAPI app with configured pipeline
    import app.api.chat as chat_router_module
    chat_router_module.chat_service = chat_service

    conv_id = "test_conversation_123"
    
    # Turn 1
    req1 = {"question": "What is the age limit?", "conversation_id": conv_id}
    res1 = client.post("/api/chat", json=req1)
    assert res1.status_code == 200, f"Chat API failed: {res1.text}"
    data1 = res1.json()
    print(f"Turn 1 Response (conv_id={data1['conversation_id']}):")
    print(f"  Answer: {data1['answer'][:100]}...")
    print(f"  Sources count: {len(data1['sources'])}")

    # Turn 2: Follow-up
    req2 = {"question": "What about upper age relaxation?", "conversation_id": conv_id}
    res2 = client.post("/api/chat", json=req2)
    assert res2.status_code == 200, f"Chat API follow-up failed: {res2.text}"
    data2 = res2.json()
    print(f"\nTurn 2 Follow-up Response:")
    print(f"  Answer: {data2['answer'][:100]}...")

    # Fetch History
    hist_res = client.get(f"/api/chat/{conv_id}")
    assert hist_res.status_code == 200, "Fetch history failed"
    hist_data = hist_res.json()
    print(f"\nConversation History Messages count: {len(hist_data['messages'])}")
    assert len(hist_data["messages"]) == 4, f"Expected 4 history messages (2 user + 2 assistant), got {len(hist_data['messages'])}"

    print("\nPhase 5 Grounded RAG Generation & Citation verification completed cleanly with 0 errors!")


if __name__ == "__main__":
    run_phase5_verification()
