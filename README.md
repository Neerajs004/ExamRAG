# ExamRAG – AI-Powered Government Exam Preparation Assistant

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-dc2626?style=for-the-badge&logo=qdrant&logoColor=white)](https://qdrant.tech)
[![Docker Compose](https://img.shields.io/badge/Docker_Compose-2.0+-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

**ExamRAG** is a production-grade, Retrieval-Augmented Generation (RAG) system built for students preparing for competitive government examinations in India (such as **RRB**, **SSC**, **UPSC**, **Banking**, and **PSU** recruitment exams).

It enables aspirants to upload official examination PDFs—such as recruitment notifications, syllabi, previous-year question papers, and official notifications—and ask natural-language questions grounded strictly in the source documents with page-level citations.

---

## 🎨 Modern Light Sage Green UI

ExamRAG features an executive, eye-friendly **Light Sage Green & Emerald** user interface (`#f2f6f3` soft sage background, translucent frosted white glass cards, emerald badges, and mint highlights).

---

## 🏛️ End-to-End System Architecture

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

## ✨ Key Features

- **Grounded AI Chat**: Returns concise, grounded answers strictly derived from uploaded documents with page-level citations.
- **Hybrid Retrieval (Dense + BM25)**: Combines dense vector embeddings (`all-MiniLM-L6-v2`) with sparse keyword matching (`Rank-BM25`) using Reciprocal Rank Fusion (RRF).
- **Cross-Encoder Reranking**: Re-scores candidate context chunks using `ms-marco-MiniLM-L-6-v2` for precise relevance.
- **Strict Anti-Hallucination Guardrails**: Falls back to *"Information not found in uploaded documents"* when sufficient evidence is missing.
- **Developer Debug Mode**: Live retrieval diagnostic scores, vector distance breakdown, and chunk snippet inspection.
- **Quantitative RAG Evaluation**: Automated Precision@K, Recall@K, Groundedness/Faithfulness, Citation Accuracy, and P95 Latency benchmarking suite.
- **Containerized Stack**: Single-command launch via Docker Compose (`examrag_frontend`, `examrag_backend`, `examrag_postgres`, `examrag_qdrant`).

---

## 💻 Tech Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Lucide Icons, Axios
- **Backend**: Python 3.11+, FastAPI, Pydantic v2, Uvicorn, SQLAlchemy (Async)
- **PDF Extraction**: PyMuPDF (`fitz`)
- **Vector Storage**: Qdrant (`qdrant-client`)
- **Metadata Database**: PostgreSQL 15 / SQLite
- **Embeddings & Reranking**: SentenceTransformers (`all-MiniLM-L6-v2`), Rank-BM25, Cross-Encoders
- **LLM Provider**: Configurable (Google Gemini, OpenAI, Grounded Mock)
- **Deployment**: Docker & Docker Compose

---

## 🚀 Quick Start (Docker Compose)

Ensure **Docker Desktop** is running, then clone and launch:

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ExamRAG.git
cd ExamRAG

# Build and start all services
docker compose up -d --build
```

### Access Services:
- **Web UI Application**: [http://localhost:3001](http://localhost:3001)
- **FastAPI Documentation & Swagger**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Backend Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)
- **Qdrant Vector Dashboard**: [http://localhost:6333/dashboard](http://localhost:6333/dashboard)

---

## 🧪 Running Pytest Test Suite

The test suite validates PDF ingestion, vector store indexing, hybrid retrieval RRF fusion, LLM pipeline guardrails, and evaluation metrics:

```bash
# Run tests inside Docker container
docker compose exec -T backend pytest tests/ -v
```

Output:
```text
======================= 31 passed in 49.63s =======================
```

---

## 🛠️ Local Development Setup (Without Docker)

### 1. Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run FastAPI backend
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 📡 API Reference Summary

- `GET /api/health` - Check backend system health & provider settings
- `POST /api/documents/upload` - Ingest, chunk, embed, and index PDF notification
- `GET /api/documents/` - List all indexed documents & chunk statistics
- `DELETE /api/documents/{id}` - Delete document and remove vector points
- `POST /api/chat` - Query grounded assistant with questions & receive citations
- `GET /api/chat/conversations/{id}` - Get chat history
- `POST /api/evaluation/run` - Execute full benchmark evaluation run

---

## 📂 Project Structure

```text
ExamRAG/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI route handlers
│   │   ├── core/           # Config, logging, security
│   │   ├── models/         # Database models
│   │   ├── rag/            # Ingestion, Chunking, Retrieval, LLM, Pipeline
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # EvaluationService & DocumentService
│   ├── evaluation/         # Evaluation datasets & benchmarks
│   ├── tests/              # Pytest test suite (31 tests)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # Layout, StatCard, Chat, Documents, Evaluation
│   │   ├── pages/          # Dashboard, Documents, Chat, Evaluation, Settings
│   │   ├── index.css       # Design tokens & glass-card utilities
│   │   └── App.jsx
│   ├── nginx.conf
│   ├── Dockerfile
│   └── package.json
├── documents/              # Sample PDF notifications
├── docker-compose.yml      # Multi-container orchestrator
├── .gitignore
└── README.md
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
