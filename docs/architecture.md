# ExamRAG End-to-End System Architecture

```
                                  USER INTERFACE (React 18 + Vite + Tailwind CSS)
                                                         │
                                               REST API Requests (Axios)
                                                         │
                                                         ▼
                                          FASTAPI BACKEND FRAMEWORK (Port 8000)
                                                         │
                      ┌──────────────────────────────────┼──────────────────────────────────┐
                      ▼                                  ▼                                  ▼
             DOCUMENT INGESTION                  HYBRID RETRIEVAL                   ANSWER GENERATION
            (PyMuPDF + Chunker)                  & RERANKING                         & GUARDRAILS
                      │                                  │                                  │
      ┌───────────────┴───────────────┐        ┌─────────┴─────────┐              ┌─────────┴─────────┐
      ▼                               ▼        ▼                   ▼              ▼                   ▼
Text Normalization             Chunking    Dense Search        BM25 Search   Prompt Builder      Mock/Gemini LLM
(exact page mapping)      (250c / 50c)   (all-MiniLM-L6)   (Rank-BM25)  (Strict Context)    (Structured Citations)
                                              │                   │
                                              └─────────┬─────────┘
                                                        ▼
                                             Reciprocal Rank Fusion
                                                    (RRF)
                                                        │
                                                        ▼
                                              Cross-Encoder Reranker
                                            (ms-marco-MiniLM-L-6-v2)
                                                        │
                                                        ▼
                                               Top Grounded Chunks
```

---

## Component Architecture

### 1. Frontend Client (`frontend/`)
- **Technology**: React 18, Vite, Tailwind CSS, Lucide React, Axios.
- **Pages**:
  - **Dashboard**: System stat counters, hybrid RAG pipeline diagram, indexed corpus overview, recommended exam queries.
  - **Document Manager**: Drag & drop PDF uploader, granular status feedback (Uploading -> Processing -> Indexed), document card grid, and metadata modal inspector.
  - **Assistant Chat**: ChatGPT-style message stream, expandable source citation pills with exact page numbers, groundedness status badge, suggested queries, and Developer Mode retrieval debug scores.
  - **Evaluation Dashboard**: Quantitative metric cards (Precision@1/3/5, Recall@1/3/5, Faithfulness, Citation Accuracy, Latency P95), rank-sensitive ablation table (BM25 vs Dense vs Hybrid vs Reranker), and latency stage breakdown bar.
  - **Settings**: Non-secret backend system configurations (Embedding model, Vector DB, Reranker, Chunk size, Top-K) and Developer Mode toggle.

### 2. FastAPI Backend (`backend/`)
- **Document Ingestion (`app/rag/ingestion.py`)**: PyMuPDF extraction preserving 1-indexed page numbers.
- **Text Chunking (`app/rag/chunking.py`)**: Smart sliding window chunking (250 chars, 50 char overlap).
- **Embeddings & Vector Store (`app/rag/embeddings.py`, `app/rag/vector_store.py`)**: SentenceTransformers `all-MiniLM-L6-v2` (384d) with Qdrant vector database.
- **Hybrid Retrieval & Reranker (`app/rag/retriever.py`, `app/rag/reranker.py`)**: Dense + Rank-BM25 with Reciprocal Rank Fusion ($k=60$) & Cross-Encoder Reranking (`ms-marco-MiniLM-L-6-v2`).
- **LLM Generation & Guardrails (`app/rag/llm.py`, `app/rag/pipeline.py`)**: Grounded prompt construction, citation mapping, and relevance threshold guardrails.
- **Evaluation Engine (`app/services/evaluation_service.py`)**: Automated benchmarking for Precision@K, Recall@K, Groundedness/Faithfulness, Citation Accuracy, and P95 Latency.
