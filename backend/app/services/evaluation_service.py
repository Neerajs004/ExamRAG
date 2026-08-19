import os
import json
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
import numpy as np
from qdrant_client import QdrantClient

from app.config import settings
from app.core.logging import logger
from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import DenseRetriever, BM25Retriever, HybridRetriever
from app.rag.reranker import CrossEncoderReranker, MockReranker
from app.rag.llm import LLMProvider
from app.rag.pipeline import RAGPipeline
from app.rag.evaluation import (
    calculate_precision_at_k,
    calculate_recall_at_k,
    calculate_page_hit_at_k,
    evaluate_faithfulness,
    evaluate_answer_relevance,
    evaluate_citation_accuracy_and_coverage,
    compute_latency_stats
)
from app.schemas.evaluation import (
    EvaluationQuestion,
    QuestionEvaluationResult,
    RetrievalMetricDetails,
    GenerationMetricDetails,
    CitationMetricDetails,
    HallucinationMetricDetails,
    LatencyMetricDetails,
    RetrieverComparisonItem,
    EvaluationReport
)


class EvaluationService:
    """Service executing RAG evaluation benchmark runs and ablation testing."""

    def __init__(self, dataset_dir: str = None, results_dir: str = None):
        if not dataset_dir:
            candidates = [
                os.getenv("EVALUATION_DATASET_DIR"),
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "evaluation", "datasets")),
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "evaluation", "datasets")),
                "/app/evaluation/datasets",
                "/app/app/evaluation/datasets",
            ]
            for cand in candidates:
                if cand and os.path.exists(cand):
                    dataset_dir = cand
                    break
            if not dataset_dir:
                dataset_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "evaluation", "datasets"))

        if not results_dir:
            candidates_res = [
                os.getenv("EVALUATION_RESULTS_DIR"),
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "evaluation", "results")),
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "evaluation", "results")),
                "/app/evaluation/results",
            ]
            for cand in candidates_res:
                if cand:
                    results_dir = cand
                    break
            if not results_dir:
                results_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "evaluation", "results"))

        self.dataset_dir = dataset_dir
        self.results_dir = results_dir
        os.makedirs(self.results_dir, exist_ok=True)

    def load_dataset(self, dataset_name: str = "multi_doc_eval") -> List[EvaluationQuestion]:
        """Load evaluation dataset JSON file."""
        filename = dataset_name if dataset_name.endswith(".json") else f"{dataset_name}.json"
        path = os.path.join(self.dataset_dir, filename)
        
        if not os.path.exists(path):
            logger.error(f"Evaluation dataset file not found at: {path}")
            raise FileNotFoundError(f"Dataset '{dataset_name}' not found at {path}")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return [EvaluationQuestion(**item) for item in data]

    def _setup_test_index(self, dataset_name: str = "multi_doc_eval"):
        """Build in-memory vector store and BM25 index for multi-doc synthetic corpus or sample PDF."""
        ingestor = PDFIngestor()
        chunker = TextChunker(chunk_size=250, chunk_overlap=50)

        all_chunks = []
        
        if "multi_doc" in dataset_name or not os.path.exists(os.path.join(self.dataset_dir, "sample_eval.json")):
            from tests.create_synthetic_corpus import generate_synthetic_corpus
            corpus_paths = generate_synthetic_corpus()
            for key, path in corpus_paths.items():
                fname = os.path.basename(path)
                doc_id = f"doc_{key}"
                pages_data, _, _ = ingestor.extract_from_path(path)
                chunks = chunker.chunk_pages(pages_data, document_id=doc_id, document_name=fname)
                all_chunks.extend(chunks)
        else:
            from tests.verify_phase2 import create_mock_rrb_notification_pdf
            pdf_bytes = create_mock_rrb_notification_pdf()
            filename = "RRB_JE_Official_Notification_2026.pdf"
            doc_id = "rrb_je_2026_cen"
            pages_data, _, _ = ingestor.extract_from_bytes(pdf_bytes, filename)
            all_chunks = chunker.chunk_pages(pages_data, document_id=doc_id, document_name=filename)

        q_client = QdrantClient(":memory:")
        embedding_provider = EmbeddingProvider()
        vector_store = VectorStoreAdapter(collection_name="eval_multi_doc_col", client_instance=q_client)

        chunk_texts = [c.text for c in all_chunks]
        embeddings = embedding_provider.embed_documents(chunk_texts)
        vector_store.upsert_chunks(all_chunks, embeddings)

        bm25_retriever = BM25Retriever()
        bm25_retriever.index_chunks(all_chunks)

        dense_retriever = DenseRetriever(vector_store=vector_store, embedding_provider=embedding_provider)
        reranker = CrossEncoderReranker()
        hybrid_retriever = HybridRetriever(dense_retriever=dense_retriever, bm25_retriever=bm25_retriever, reranker=reranker)

        llm_provider = LLMProvider(provider="mock")
        pipeline = RAGPipeline(retriever=hybrid_retriever, llm_provider=llm_provider)

        return hybrid_retriever, pipeline, all_chunks

    def run_evaluation(
        self,
        dataset_name: str = "multi_doc_eval",
        top_k: int = 5,
        include_per_question: bool = True,
        include_ablation: bool = True
    ) -> EvaluationReport:
        """Run complete RAG evaluation dataset benchmark and produce structured report."""
        logger.info(f"Starting RAG Evaluation run for dataset '{dataset_name}' (top_k={top_k})...")
        questions = self.load_dataset(dataset_name)
        hybrid_retriever, pipeline, all_chunks_list = self._setup_test_index(dataset_name)
        
        # Build chunk map for full text lookup in faithfulness evaluation
        chunk_map = {c.chunk_id: c.text for c in all_chunks_list}

        per_question_results: List[QuestionEvaluationResult] = []

        # Metric accumulators
        p1_list, p3_list, p5_list = [], [], []
        r1_list, r3_list, r5_list = [], [], []
        page_hit_1_list, page_hit_3_list, page_hit_5_list = [], [], []
        faithfulness_list, relevance_list = [], []
        citation_acc_list, citation_cov_list = [], []
        
        ungrounded_total = 0
        ungrounded_rejected = 0

        dense_latencies, bm25_latencies, rrf_latencies, rerank_latencies, total_latencies = [], [], [], [], []
        llm_latencies = []

        category_metrics: Dict[str, Dict[str, List[float]]] = {}

        for q in questions:
            cat = q.category
            if cat not in category_metrics:
                category_metrics[cat] = {"p5": [], "r5": [], "hit5": [], "faith": [], "rel": []}

            is_ungrounded = (cat == "ungrounded")
            
            # Step 1: Retrieval + Latency
            retrieved_chunks, lat_metrics = hybrid_retriever.retrieve_with_latency(q.question, top_k=top_k)
            ret_ids = [c["chunk_id"] for c in retrieved_chunks]
            ret_pages = [c["page_number"] for c in retrieved_chunks]

            dense_latencies.append(lat_metrics["dense_latency_ms"])
            bm25_latencies.append(lat_metrics["bm25_latency_ms"])
            rrf_latencies.append(lat_metrics["rrf_latency_ms"])
            rerank_latencies.append(lat_metrics["rerank_latency_ms"])

            # Retrieval Metrics
            p1 = calculate_precision_at_k(ret_ids, q.relevant_chunks, 1)
            p3 = calculate_precision_at_k(ret_ids, q.relevant_chunks, 3)
            p5 = calculate_precision_at_k(ret_ids, q.relevant_chunks, 5)
            r1 = calculate_recall_at_k(ret_ids, q.relevant_chunks, 1)
            r3 = calculate_recall_at_k(ret_ids, q.relevant_chunks, 3)
            r5 = calculate_recall_at_k(ret_ids, q.relevant_chunks, 5)
            hit1 = calculate_page_hit_at_k(ret_pages, q.relevant_pages, 1)
            hit3 = calculate_page_hit_at_k(ret_pages, q.relevant_pages, 3)
            hit5 = calculate_page_hit_at_k(ret_pages, q.relevant_pages, 5)

            p1_list.append(p1)
            p3_list.append(p3)
            p5_list.append(p5)
            r1_list.append(r1)
            r3_list.append(r3)
            r5_list.append(r5)
            page_hit_1_list.append(hit1)
            page_hit_3_list.append(hit3)
            page_hit_5_list.append(hit5)

            category_metrics[cat]["p5"].append(p5)
            category_metrics[cat]["r5"].append(r5)
            category_metrics[cat]["hit5"].append(hit5)

            # Step 2: Answer Generation + Citations
            t_gen_start = time.perf_counter()
            rag_output = pipeline.answer_question(q.question, conversation_id="eval_run")
            llm_ms = round((time.perf_counter() - t_gen_start) * 1000, 2)
            llm_latencies.append(llm_ms)
            
            total_ms = round(lat_metrics["total_latency_ms"] + llm_ms, 2)
            total_latencies.append(total_ms)

            actual_answer = rag_output["answer"]
            citations = rag_output["sources"]
            
            # FIX FOR ISSUE 1: Use FULL chunk text, not 120-char text_snippet!
            full_context_list = [chunk_map.get(c["chunk_id"], "") for c in retrieved_chunks]
            full_context_text = " ".join(full_context_list)

            # Step 3: Generation & Citation Evaluation
            faith_score = evaluate_faithfulness(actual_answer, full_context_text, is_ungrounded)
            rel_score = evaluate_answer_relevance(q.question, actual_answer, is_ungrounded)
            cit_acc, cit_cov = evaluate_citation_accuracy_and_coverage(citations, retrieved_chunks, is_ungrounded)

            faithfulness_list.append(faith_score)
            relevance_list.append(rel_score)
            citation_acc_list.append(cit_acc)
            citation_cov_list.append(cit_cov)

            category_metrics[cat]["faith"].append(faith_score)
            category_metrics[cat]["rel"].append(rel_score)

            # Ungrounded check
            is_rejected = False
            if is_ungrounded:
                ungrounded_total += 1
                if actual_answer == RAGPipeline.INSUFFICIENT_INFO_MSG:
                    ungrounded_rejected += 1
                    is_rejected = True

            pq_res = QuestionEvaluationResult(
                id=q.id,
                category=cat,
                question=q.question,
                expected_answer=q.expected_answer,
                actual_answer=actual_answer,
                retrieval_precision_at_5=p5,
                retrieval_recall_at_5=r5,
                page_hit_at_5=bool(hit5 > 0.0),
                faithfulness_score=faith_score,
                answer_relevance_score=rel_score,
                citation_accuracy=cit_acc,
                is_ungrounded=is_ungrounded,
                correctly_rejected=is_rejected,
                latency_total_ms=total_ms
            )
            per_question_results.append(pq_res)

        # Aggregate Metrics
        retrieval_summary = RetrievalMetricDetails(
            precision_at_1=round(float(np.mean(p1_list)), 4),
            precision_at_3=round(float(np.mean(p3_list)), 4),
            precision_at_5=round(float(np.mean(p5_list)), 4),
            recall_at_1=round(float(np.mean(r1_list)), 4),
            recall_at_3=round(float(np.mean(r3_list)), 4),
            recall_at_5=round(float(np.mean(r5_list)), 4),
            page_hit_at_1=round(float(np.mean(page_hit_1_list)), 4),
            page_hit_at_3=round(float(np.mean(page_hit_3_list)), 4),
            page_hit_at_5=round(float(np.mean(page_hit_5_list)), 4)
        )

        generation_summary = GenerationMetricDetails(
            faithfulness=round(float(np.mean(faithfulness_list)), 4),
            answer_relevance=round(float(np.mean(relevance_list)), 4)
        )

        citation_summary = CitationMetricDetails(
            accuracy=round(float(np.mean(citation_acc_list)), 4),
            coverage=round(float(np.mean(citation_cov_list)), 4)
        )

        ungrounded_rate = float(ungrounded_rejected / ungrounded_total) if ungrounded_total > 0 else 1.0
        hallucination_summary = HallucinationMetricDetails(
            ungrounded_rejection_rate=round(ungrounded_rate, 4)
        )

        avg_lat, med_lat, p95_lat = compute_latency_stats(total_latencies)
        latency_summary = LatencyMetricDetails(
            average_ms=avg_lat,
            median_ms=med_lat,
            p95_ms=p95_lat,
            dense_avg_ms=round(float(np.mean(dense_latencies)), 2),
            bm25_avg_ms=round(float(np.mean(bm25_latencies)), 2),
            rrf_avg_ms=round(float(np.mean(rrf_latencies)), 2),
            rerank_avg_ms=round(float(np.mean(rerank_latencies)), 2),
            llm_avg_ms=round(float(np.mean(llm_latencies)), 2)
        )

        # Aggregate Category Breakdown
        category_breakdown_summary = {}
        for cat, m in category_metrics.items():
            category_breakdown_summary[cat] = {
                "precision_at_5": round(float(np.mean(m["p5"])), 4),
                "recall_at_5": round(float(np.mean(m["r5"])), 4),
                "page_hit_at_5": round(float(np.mean(m["hit5"])), 4),
                "faithfulness": round(float(np.mean(m["faith"])), 4),
                "answer_relevance": round(float(np.mean(m["rel"])), 4)
            }

        # Step 4: Retriever Ablation Comparison (Dense vs BM25 vs Hybrid vs Reranker)
        ablation_comparison = []
        if include_ablation:
            ablation_comparison = self._run_ablation_comparison(questions, hybrid_retriever, top_k=top_k)

        timestamp_str = datetime.utcnow().strftime("%Y_%m_%d_%H%M%S")
        report = EvaluationReport(
            dataset=dataset_name,
            questions_count=len(questions),
            retrieval=retrieval_summary,
            generation=generation_summary,
            citations=citation_summary,
            hallucination=hallucination_summary,
            latency=latency_summary,
            category_breakdown=category_breakdown_summary,
            retriever_comparison=ablation_comparison,
            per_question_results=per_question_results if include_per_question else None,
            timestamp=timestamp_str
        )

        # Save result JSON file
        out_filename = f"eval_{timestamp_str}.json"
        out_path = os.path.join(self.results_dir, out_filename)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(report.model_dump_json(indent=2))

        logger.info(f"Evaluation finished! Result report saved to {out_path}")

        return report

    def _run_ablation_comparison(self, questions: List[EvaluationQuestion], hybrid_retriever: HybridRetriever, top_k: int = 5) -> List[RetrieverComparisonItem]:
        """Ablation benchmark comparing Dense, BM25, Hybrid RRF, and Hybrid + Reranker."""
        configurations = [
            ("Dense Only", lambda q: hybrid_retriever.dense_results(q, top_k=top_k)),
            ("BM25 Only", lambda q: hybrid_retriever.bm25_results(q, top_k=top_k)),
            ("Hybrid RRF", lambda q: hybrid_retriever.fused_results(q, top_k=top_k)),
            ("Hybrid + Reranker", lambda q: hybrid_retriever.retrieve(q, top_k=top_k))
        ]

        comparison_items = []

        for name, retrieve_fn in configurations:
            p1_list, p3_list, p5_list = [], [], []
            r1_list, r3_list, r5_list = [], [], []
            hit5_list, lat_list = [], []

            for q in questions:
                if q.category == "ungrounded":
                    continue
                t0 = time.perf_counter()
                results = retrieve_fn(q.question)
                elapsed_ms = (time.perf_counter() - t0) * 1000
                lat_list.append(elapsed_ms)

                ret_ids = [c["chunk_id"] for c in results]
                ret_pages = [c["page_number"] for c in results]

                p1_list.append(calculate_precision_at_k(ret_ids, q.relevant_chunks, 1))
                p3_list.append(calculate_precision_at_k(ret_ids, q.relevant_chunks, 3))
                p5_list.append(calculate_precision_at_k(ret_ids, q.relevant_chunks, top_k))
                
                r1_list.append(calculate_recall_at_k(ret_ids, q.relevant_chunks, 1))
                r3_list.append(calculate_recall_at_k(ret_ids, q.relevant_chunks, 3))
                r5_list.append(calculate_recall_at_k(ret_ids, q.relevant_chunks, top_k))

                hit5_list.append(calculate_page_hit_at_k(ret_pages, q.relevant_pages, top_k))

            item = RetrieverComparisonItem(
                retriever_type=name,
                precision_at_1=round(float(np.mean(p1_list)), 4) if p1_list else 0.0,
                precision_at_3=round(float(np.mean(p3_list)), 4) if p3_list else 0.0,
                precision_at_5=round(float(np.mean(p5_list)), 4) if p5_list else 0.0,
                recall_at_1=round(float(np.mean(r1_list)), 4) if r1_list else 0.0,
                recall_at_3=round(float(np.mean(r3_list)), 4) if r3_list else 0.0,
                recall_at_5=round(float(np.mean(r5_list)), 4) if r5_list else 0.0,
                page_hit_at_5=round(float(np.mean(hit5_list)), 4) if hit5_list else 0.0,
                average_latency_ms=round(float(np.mean(lat_list)), 2) if lat_list else 0.0
            )
            comparison_items.append(item)

        return comparison_items
