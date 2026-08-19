import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app.rag.evaluation import (
    calculate_precision_at_k,
    calculate_recall_at_k,
    calculate_page_hit_at_k,
    evaluate_faithfulness,
    evaluate_answer_relevance,
    evaluate_citation_accuracy_and_coverage,
    compute_latency_stats
)
from app.services.evaluation_service import EvaluationService


def test_precision_at_k_calculation():
    retrieved = ["c1", "c2", "c3", "c4", "c5"]
    relevant = ["c1", "c3", "c99"]

    p1 = calculate_precision_at_k(retrieved, relevant, k=1)
    p3 = calculate_precision_at_k(retrieved, relevant, k=3)
    p5 = calculate_precision_at_k(retrieved, relevant, k=5)

    assert p1 == 1.0
    assert round(p3, 2) == 0.67
    assert p5 == 0.4


def test_recall_at_k_calculation():
    retrieved = ["c1", "c2", "c3", "c4", "c5"]
    relevant = ["c1", "c3", "c99"]

    r1 = calculate_recall_at_k(retrieved, relevant, k=1)
    r3 = calculate_recall_at_k(retrieved, relevant, k=3)
    r5 = calculate_recall_at_k(retrieved, relevant, k=5)

    assert round(r1, 2) == 0.33
    assert round(r3, 2) == 0.67
    assert round(r5, 2) == 0.67


def test_page_hit_at_k_calculation():
    retrieved_pages = [1, 3, 5]
    relevant_pages = [2, 3]

    hit1 = calculate_page_hit_at_k(retrieved_pages, relevant_pages, k=1)
    hit3 = calculate_page_hit_at_k(retrieved_pages, relevant_pages, k=3)

    assert hit1 == 0.0
    assert hit3 == 1.0


def test_faithfulness_and_relevance_evaluations():
    context = "The application fee for general candidates is Rs 500."
    answer = "Based on documents: The application fee for general candidates is Rs 500."

    faith = evaluate_faithfulness(answer, context)
    rel = evaluate_answer_relevance("What is the application fee?", answer)

    assert faith >= 0.8
    assert rel >= 0.75


def test_citation_accuracy_validation():
    citations = [
        {"chunk_id": "c1", "document_name": "RRB.pdf", "page_number": 2}
    ]
    retrieved_chunks = [
        {"chunk_id": "c1", "text": "...", "document_name": "RRB.pdf", "page_number": 2}
    ]

    acc, cov = evaluate_citation_accuracy_and_coverage(citations, retrieved_chunks)
    assert acc == 1.0
    assert cov == 1.0


def test_latency_p95_stats():
    latencies = [10.0, 20.0, 30.0, 40.0, 50.0, 100.0, 200.0, 300.0, 400.0, 500.0]
    avg, med, p95 = compute_latency_stats(latencies)

    assert avg == 165.0
    assert med == 75.0
    assert p95 > 400.0


def test_dataset_loading():
    service = EvaluationService()
    dataset = service.load_dataset("sample_eval")

    assert len(dataset) >= 20
    q1 = dataset[0]
    assert q1.id == "q001"
    assert q1.question != ""
    assert len(q1.relevant_chunks) > 0
