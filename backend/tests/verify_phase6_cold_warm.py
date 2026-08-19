import sys
import os
import time
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.evaluation_service import EvaluationService


def run_latency_audit():
    print("=== ExamRAG Phase 6.1 Latency Audit: Cold Start vs Warm Latency ===")

    service = EvaluationService()
    questions = service.load_dataset("multi_doc_eval")

    # Step 1: Measure Cold Start Latency (First query execution)
    t0_cold = time.perf_counter()
    hybrid_retriever, pipeline, _ = service._setup_test_index("multi_doc_eval")
    cold_setup_ms = (time.perf_counter() - t0_cold) * 1000

    q1 = questions[0]
    t0_q1 = time.perf_counter()
    out1 = pipeline.answer_question(q1.question)
    cold_query_ms = (time.perf_counter() - t0_q1) * 1000
    total_cold_start_ms = round(cold_setup_ms + cold_query_ms, 2)

    print(f"Cold-Start Setup Latency:  {cold_setup_ms:.2f} ms")
    print(f"Cold-Start Query Latency:  {cold_query_ms:.2f} ms")
    print(f"Total Cold-Start Latency:  {total_cold_start_ms:.2f} ms")

    # Step 2: Measure Warm Latency across remaining 29 questions
    warm_latencies = []
    dense_warm, bm25_warm, rrf_warm, rerank_warm, llm_warm = [], [], [], [], []

    for q in questions[1:]:
        t0 = time.perf_counter()
        ret_chunks, lat_metrics = hybrid_retriever.retrieve_with_latency(q.question, top_k=5)
        
        t_llm = time.perf_counter()
        out = pipeline.answer_question(q.question)
        llm_ms = (time.perf_counter() - t_llm) * 1000
        
        tot_ms = lat_metrics["total_latency_ms"] + llm_ms
        warm_latencies.append(tot_ms)

        dense_warm.append(lat_metrics["dense_latency_ms"])
        bm25_warm.append(lat_metrics["bm25_latency_ms"])
        rrf_warm.append(lat_metrics["rrf_latency_ms"])
        rerank_warm.append(lat_metrics["rerank_latency_ms"])
        llm_warm.append(llm_ms)

    avg_warm = round(float(np.mean(warm_latencies)), 2)
    med_warm = round(float(np.median(warm_latencies)), 2)
    p95_warm = round(float(np.percentile(warm_latencies, 95)), 2)

    print("\n--- WARM LATENCY METRICS (29 Queries) ---")
    print(f"  Average Warm Latency: {avg_warm} ms")
    print(f"  Median Warm Latency:  {med_warm} ms")
    print(f"  P95 Warm Latency:     {p95_warm} ms")
    print(f"  Warm Stage Averages: Dense={np.mean(dense_warm):.2f}ms | BM25={np.mean(bm25_warm):.2f}ms | RRF={np.mean(rrf_warm):.2f}ms | Rerank={np.mean(rerank_warm):.2f}ms | LLM={np.mean(llm_warm):.2f}ms")


if __name__ == "__main__":
    run_latency_audit()
