# ExamRAG Automated Evaluation & Ablation Framework

## Overview

In production Retrieval-Augmented Generation (RAG) systems, evaluation is essential to measure whether architectural improvements (such as hybrid search or cross-encoder reranking) actually increase precision, recall, and answer quality without introducing latency bottlenecks or hallucinations.

ExamRAG separates evaluation into two distinct components:
1. **Retrieval Evaluation**: Evaluates whether the system retrieves the correct document chunks and pages from the database.
2. **Generation Evaluation**: Evaluates whether the LLM synthesizes grounded, faithful, relevant answers with accurate source citations and rejects ungrounded/off-topic questions.

---

## Key Metrics & Definitions

### 1. Retrieval Precision@K
- **Definition**: The proportion of retrieved chunks in top $K$ that are ground-truth relevant.
  $$\text{Precision@K} = \frac{|\text{Retrieved Top } K \cap \text{Ground-Truth Relevant Chunks}|}{K}$$
- **Usage**: Evaluates prompt context cleanliness. Higher precision prevents noise in the LLM prompt.

### 2. Retrieval Recall@K
- **Definition**: The proportion of total ground-truth relevant chunks returned in top $K$.
  $$\text{Recall@K} = \frac{|\text{Retrieved Top } K \cap \text{Ground-Truth Relevant Chunks}|}{|\text{Total Ground-Truth Relevant Chunks}|}$$
- **Usage**: Measures retrieval completeness. Ensures critical facts (such as eligibility criteria or deadlines) are not missed.

### 3. Page Hit Rate@K (PageHit@K)
- **Definition**: Boolean flag ($1.0$ or $0.0$) indicating whether at least one chunk in top $K$ belongs to a ground-truth relevant page number.
- **Usage**: Essential for citation accuracy in ExamRAG since citations link directly to 1-indexed PDF page numbers.

### 4. Answer Faithfulness / Groundedness
- **Definition**: Evaluates whether claims in the generated answer are strictly supported by retrieved context chunks (score range: $0.0$ to $1.0$).
- **Usage**: Prevents LLM hallucinations.

### 5. Answer Relevance
- **Definition**: Evaluates whether the generated answer directly addresses the user's question (score range: $0.0$ to $1.0$).

### 6. Citation Accuracy & Coverage
- **Citation Accuracy**: Percentage of generated citations where `{ document_name, page_number, chunk_id }` exactly match retrieved backend context chunks.
- **Citation Coverage**: Percentage of grounded questions that receive at least one valid source citation.

### 7. Ungrounded Rejection Rate
- **Definition**: Percentage of unanswerable / off-topic questions correctly defaulting to:
  `"I could not find sufficient information in the uploaded documents."`
- **Usage**: Primary metric for hallucination prevention.

### 8. Latency Distribution Metrics
- Measured across: `dense_ms`, `bm25_ms`, `rrf_ms`, `rerank_ms`, `llm_ms`, and `total_ms`.
- Reported using **Average**, **Median**, and **P95** percentile latency.

---

## Retriever Pipeline Ablation Analysis

Ablation testing evaluates the incremental impact of each retrieval stage:

| Retriever Pipeline | Precision@5 | Recall@5 | PageHit@5 | Latency (ms) |
|---|---|---|---|---|
| **Dense Search Only** | Evaluated | Evaluated | Evaluated | Low (~15ms) |
| **BM25 Search Only** | Evaluated | Evaluated | Evaluated | Ultra-low (~0.2ms) |
| **Hybrid RRF (Dense + BM25)** | Elevated | Elevated | Elevated | Low (~20ms) |
| **Hybrid + Cross-Encoder Reranker** | Highest | Highest | Highest | Optimal (~90ms) |

### Key Findings & Trade-offs
1. **Dense Search**: Excellent for conceptual / semantic queries ("What are the selection stages?"), but struggles with exact codes or numbers (e.g. `"CEN 03/2026"` or `"Rs 500"`).
2. **BM25 Search**: Excellent for exact numbers, dates, and codes, but fails on semantic paraphrasing.
3. **Reciprocal Rank Fusion (RRF)**: Merges rank lists without requiring score normalization ($k=60$).
4. **Cross-Encoder Reranker**: Performs deep cross-attention over top candidate pairs, boosting top-1 precision and eliminating irrelevant chunks before prompt construction.
