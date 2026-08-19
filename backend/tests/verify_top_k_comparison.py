import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.evaluation_service import EvaluationService


def run_top_k_analysis():
    print("=== ExamRAG Phase 6.1 Audit: FINAL_TOP_K Sensitivity Benchmark (K=1 vs 3 vs 5) ===")

    service = EvaluationService()

    for k in [1, 3, 5]:
        report = service.run_evaluation(dataset_name="multi_doc_eval", top_k=k, include_ablation=False)
        print(f"\n--- TOP_K = {k} ---")
        print(f"  Precision@{k}:    {getattr(report.retrieval, f'precision_at_{k}'):.4f}")
        print(f"  Recall@{k}:       {getattr(report.retrieval, f'recall_at_{k}'):.4f}")
        print(f"  PageHit@{k}:      {getattr(report.retrieval, f'page_hit_at_{k}'):.4f}")
        print(f"  Faithfulness:   {report.generation.faithfulness:.4f}")
        print(f"  Relevance:      {report.generation.answer_relevance:.4f}")
        print(f"  Citation Acc:   {report.citations.accuracy:.4f}")
        print(f"  Avg Latency:    {report.latency.average_ms} ms")


if __name__ == "__main__":
    run_top_k_analysis()
