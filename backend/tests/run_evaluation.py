import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.evaluation_service import EvaluationService


def main():
    print("==========================================================================================")
    print("                      EXAMRAG MULTI-DOCUMENT AUTOMATED RAG EVALUATION                     ")
    print("==========================================================================================")

    service = EvaluationService()
    dataset_name = sys.argv[1] if len(sys.argv) > 1 else "multi_doc_eval"
    report = service.run_evaluation(dataset_name=dataset_name, top_k=5, include_ablation=True)

    print(f"\nDataset: {report.dataset} | Total Questions Evaluated: {report.questions_count}")

    print("\n--- RETRIEVAL METRICS ---")
    print(f"  Precision@1: {report.retrieval.precision_at_1:.4f} ({report.retrieval.precision_at_1*100:.1f}%)")
    print(f"  Precision@3: {report.retrieval.precision_at_3:.4f} ({report.retrieval.precision_at_3*100:.1f}%)")
    print(f"  Precision@5: {report.retrieval.precision_at_5:.4f} ({report.retrieval.precision_at_5*100:.1f}%)")
    print(f"  Recall@1:    {report.retrieval.recall_at_1:.4f} ({report.retrieval.recall_at_1*100:.1f}%)")
    print(f"  Recall@3:    {report.retrieval.recall_at_3:.4f} ({report.retrieval.recall_at_3*100:.1f}%)")
    print(f"  Recall@5:    {report.retrieval.recall_at_5:.4f} ({report.retrieval.recall_at_5*100:.1f}%)")
    print(f"  PageHit@5:   {report.retrieval.page_hit_at_5:.4f} ({report.retrieval.page_hit_at_5*100:.1f}%)")

    print("\n--- GENERATION & ANTI-HALLUCINATION METRICS ---")
    print(f"  Faithfulness / Groundedness: {report.generation.faithfulness:.4f} ({report.generation.faithfulness*100:.1f}%)")
    print(f"  Answer Relevance:            {report.generation.answer_relevance:.4f} ({report.generation.answer_relevance*100:.1f}%)")
    print(f"  Citation Accuracy:           {report.citations.accuracy:.4f} ({report.citations.accuracy*100:.1f}%)")
    print(f"  Citation Coverage:           {report.citations.coverage:.4f} ({report.citations.coverage*100:.1f}%)")
    print(f"  Ungrounded Rejection Rate:   {report.hallucination.ungrounded_rejection_rate:.4f} ({report.hallucination.ungrounded_rejection_rate*100:.1f}%)")

    print("\n--- LATENCY METRICS (ms) ---")
    print(f"  Average Latency: {report.latency.average_ms}ms")
    print(f"  Median Latency:  {report.latency.median_ms}ms")
    print(f"  P95 Latency:     {report.latency.p95_ms}ms")
    print(f"  Stage Breakdown: Dense={report.latency.dense_avg_ms}ms | BM25={report.latency.bm25_avg_ms}ms | RRF={report.latency.rrf_avg_ms}ms | Rerank={report.latency.rerank_avg_ms}ms | LLM={report.latency.llm_avg_ms}ms")

    if report.retriever_comparison:
        print("\n=========================================================================================================")
        print("                                  RETRIEVAL PIPELINE ABLATION COMPARISON                                 ")
        print("=========================================================================================================")
        print(f"| {'Retriever Stage':<18} | {'P@1':<8} | {'P@3':<8} | {'P@5':<8} | {'R@1':<8} | {'R@3':<8} | {'R@5':<8} | {'Avg Latency':<11} |")
        print(f"|{'-'*20}|{'-'*10}|{'-'*10}|{'-'*10}|{'-'*10}|{'-'*10}|{'-'*10}|{'-'*13}|")
        for item in report.retriever_comparison:
            print(f"| {item.retriever_type:<18} | {item.precision_at_1:<8.4f} | {item.precision_at_3:<8.4f} | {item.precision_at_5:<8.4f} | {item.recall_at_1:<8.4f} | {item.recall_at_3:<8.4f} | {item.recall_at_5:<8.4f} | {item.average_latency_ms:<9.2f}ms |")
        print("=" * 105)

    print("\nEvaluation execution completed successfully!")


if __name__ == "__main__":
    main()
