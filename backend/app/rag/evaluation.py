import numpy as np
import re
from typing import List, Dict, Any, Tuple


def calculate_precision_at_k(retrieved_chunk_ids: List[str], relevant_chunk_ids: List[str], k: int) -> float:
    """Calculate Retrieval Precision@K = (relevant retrieved chunks in top K) / K."""
    if k <= 0 or not retrieved_chunk_ids:
        return 0.0
    top_k_ids = retrieved_chunk_ids[:k]
    relevant_set = set(relevant_chunk_ids)
    if not relevant_set:
        return 0.0
    hits = sum(1 for cid in top_k_ids if cid in relevant_set)
    return round(float(hits / k), 4)


def calculate_recall_at_k(retrieved_chunk_ids: List[str], relevant_chunk_ids: List[str], k: int) -> float:
    """Calculate Retrieval Recall@K = (relevant retrieved chunks in top K) / (total relevant chunks)."""
    if not relevant_chunk_ids:
        return 1.0 if not retrieved_chunk_ids else 0.0
    top_k_ids = retrieved_chunk_ids[:k]
    relevant_set = set(relevant_chunk_ids)
    hits = sum(1 for cid in top_k_ids if cid in relevant_set)
    return round(float(hits / len(relevant_set)), 4)


def calculate_page_hit_at_k(retrieved_pages: List[int], relevant_pages: List[int], k: int) -> float:
    """Calculate PageHit@K = 1.0 if any top-K retrieved chunk's page matches relevant_pages else 0.0."""
    if not relevant_pages or not retrieved_pages:
        return 0.0
    top_k_pages = set(retrieved_pages[:k])
    relevant_set = set(relevant_pages)
    hit = any(p in relevant_set for p in top_k_pages)
    return 1.0 if hit else 0.0


def evaluate_faithfulness(actual_answer: str, retrieved_context_text: str, is_ungrounded: bool = False) -> float:
    """Evaluate answer faithfulness/groundedness (0.0 to 1.0) against retrieved context."""
    if is_ungrounded:
        if "could not find" in actual_answer.lower() or "insufficient" in actual_answer.lower():
            return 1.0
        return 0.0

    if not actual_answer or not retrieved_context_text:
        return 0.0

    answer_words = set(re.findall(r"\b[a-zA-Z0-9]{3,}\b", actual_answer.lower()))
    stopwords = {"based", "provided", "documents", "document", "according", "following", "this", "that", "with", "from"}
    answer_keywords = answer_words - stopwords

    if not answer_keywords:
        return 1.0

    context_text_lower = retrieved_context_text.lower()
    supported_count = sum(1 for kw in answer_keywords if kw in context_text_lower)

    return round(float(supported_count / len(answer_keywords)), 4)


def evaluate_answer_relevance(question: str, actual_answer: str, is_ungrounded: bool = False) -> float:
    """Evaluate answer relevance (0.0 to 1.0) addressing the question."""
    if is_ungrounded:
        if "could not find" in actual_answer.lower() or "insufficient" in actual_answer.lower():
            return 1.0
        return 0.0

    if not question or not actual_answer:
        return 0.0

    q_words = set(re.findall(r"\b[a-zA-Z0-9]{3,}\b", question.lower()))
    stopwords = {"what", "where", "when", "which", "how", "this", "that", "does", "is", "are"}
    q_keywords = q_words - stopwords

    if not q_keywords:
        return 1.0

    answer_lower = actual_answer.lower()
    matched = sum(1 for kw in q_keywords if kw in answer_lower)

    # Basic length & keyword matching ratio
    base_score = float(matched / len(q_keywords))
    if len(actual_answer.strip()) > 15:
        base_score = max(base_score, 0.75)

    return round(min(1.0, base_score), 4)


def evaluate_citation_accuracy_and_coverage(
    citations: List[Dict[str, Any]],
    retrieved_chunks: List[Dict[str, Any]],
    is_ungrounded: bool = False
) -> Tuple[float, float]:
    """Calculate citation accuracy and citation coverage."""
    if is_ungrounded:
        # Ungrounded questions should not produce citations
        accuracy = 1.0 if not citations else 0.0
        coverage = 1.0 if not citations else 0.0
        return accuracy, coverage

    if not citations:
        return 0.0, 0.0

    retrieved_map = {c.get("chunk_id"): (c.get("document_name"), c.get("page_number")) for c in retrieved_chunks}

    valid_citations = 0
    for cite in citations:
        cid = cite.get("chunk_id")
        doc_name = cite.get("document_name")
        page_num = cite.get("page_number")

        if cid in retrieved_map:
            ret_doc, ret_page = retrieved_map[cid]
            if doc_name == ret_doc and page_num == ret_page:
                valid_citations += 1

    accuracy = round(float(valid_citations / len(citations)), 4)
    coverage = 1.0 if valid_citations > 0 else 0.0

    return accuracy, coverage


def compute_latency_stats(latencies: List[float]) -> Tuple[float, float, float]:
    """Compute average, median, and P95 latency from metric list."""
    if not latencies:
        return 0.0, 0.0, 0.0
    arr = np.array(latencies)
    avg = round(float(np.mean(arr)), 2)
    med = round(float(np.median(arr)), 2)
    p95 = round(float(np.percentile(arr, 95)), 2)
    return avg, med, p95
