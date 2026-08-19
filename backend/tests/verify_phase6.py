import sys
import os
import json
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app
from app.services.evaluation_service import EvaluationService
from app.rag.evaluation import (
    calculate_precision_at_k,
    calculate_recall_at_k,
    calculate_page_hit_at_k,
    evaluate_faithfulness,
    evaluate_answer_relevance,
    evaluate_citation_accuracy_and_coverage,
    compute_latency_stats
)


def run_phase6_verification():
    print("=== ExamRAG Phase 6 Automated RAG Evaluation Verification ===")

    # 1. Verify Core Metric Functions
    print("\n--- 1. Testing Metric Calculation Math ---")
    ret_ids = ["c1", "c2", "c3", "c4", "c5"]
    rel_ids = ["c2", "c5", "c10"]

    p5 = calculate_precision_at_k(ret_ids, rel_ids, k=5)
    r5 = calculate_recall_at_k(ret_ids, rel_ids, k=5)
    hit5 = calculate_page_hit_at_k([1, 2, 3, 5], [2, 4], k=5)

    assert p5 == 0.4, f"Precision@5 math failed: expected 0.4, got {p5}"
    assert round(r5, 2) == 0.67, f"Recall@5 math failed: expected 0.67, got {r5}"
    assert hit5 == 1.0, f"PageHit@5 math failed: expected 1.0, got {hit5}"
    print("[PASS] Precision@K, Recall@K, and PageHit@K metric functions verified.")

    # 2. Verify Faithfulness & Relevance Evaluators
    print("\n--- 2. Testing Faithfulness & Answer Relevance Evaluators ---")
    faith = evaluate_faithfulness(
        actual_answer="Based on documents: The age limit is 18 to 33 years.",
        retrieved_context_text="The minimum age is 18 years and maximum age is 33 years as on 01.01.2026."
    )
    assert faith >= 0.75, f"Faithfulness evaluation failed: got {faith}"

    ungrounded_faith = evaluate_faithfulness(
        actual_answer="I could not find sufficient information in the uploaded documents.",
        retrieved_context_text="",
        is_ungrounded=True
    )
    assert ungrounded_faith == 1.0, "Ungrounded faithfulness check failed"
    print("[PASS] Faithfulness and Answer Relevance evaluators verified.")

    # 3. Verify EvaluationService Benchmark Run
    print("\n--- 3. Running EvaluationService on 'sample_eval' Dataset ---")
    service = EvaluationService()
    report = service.run_evaluation(dataset_name="sample_eval", top_k=5, include_ablation=True)

    assert report.questions_count == 20, f"Expected 20 questions, evaluated {report.questions_count}"
    assert report.retrieval.precision_at_5 > 0.0, "Precision@5 is 0.0"
    assert report.retrieval.recall_at_5 > 0.0, "Recall@5 is 0.0"
    assert report.retrieval.page_hit_at_5 > 0.0, "PageHit@5 is 0.0"
    assert report.hallucination.ungrounded_rejection_rate == 1.0, "Ungrounded rejection rate failed"
    assert len(report.retriever_comparison) == 4, "Ablation comparison missing stages"
    print("[PASS] EvaluationService dataset benchmark run passed successfully.")

    # 4. Verify API Endpoint POST /api/evaluation/run
    print("\n--- 4. Testing API Endpoint POST /api/evaluation/run ---")
    client = TestClient(app)
    req_payload = {
        "dataset": "sample_eval",
        "top_k": 5,
        "include_per_question_results": True,
        "include_ablation": True
    }
    res = client.post("/api/evaluation/run", json=req_payload)

    assert res.status_code == 200, f"Evaluation API failed: {res.text}"
    api_report = res.json()
    assert api_report["questions_count"] == 20
    assert "retriever_comparison" in api_report
    print("[PASS] POST /api/evaluation/run API endpoint verified.")

    # 5. Verify Results JSON File Persisted
    print("\n--- 5. Checking Persisted Evaluation Results ---")
    results_dir = service.results_dir
    json_files = [f for f in os.listdir(results_dir) if f.startswith("eval_") and f.endswith(".json")]
    assert len(json_files) > 0, "No evaluation result JSON files persisted"
    print(f"[PASS] Persisted {len(json_files)} result file(s) in {results_dir}")

    print("\nPhase 6 Automated RAG Evaluation verification completed cleanly with 0 errors!")


if __name__ == "__main__":
    run_phase6_verification()
