from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class EvaluationQuestion(BaseModel):
    """Schema representing an evaluation question benchmark item."""
    id: str
    category: str = "general"
    question: str
    expected_answer: str
    relevant_chunks: List[str] = Field(default_factory=list)
    relevant_pages: List[int] = Field(default_factory=list)
    document: str = ""


class RetrievalMetricDetails(BaseModel):
    """Retrieval precision, recall, and page hit rate metrics."""
    precision_at_1: float = 0.0
    precision_at_3: float = 0.0
    precision_at_5: float = 0.0
    recall_at_1: float = 0.0
    recall_at_3: float = 0.0
    recall_at_5: float = 0.0
    page_hit_at_1: float = 0.0
    page_hit_at_3: float = 0.0
    page_hit_at_5: float = 0.0


class GenerationMetricDetails(BaseModel):
    """Generation faithfulness and answer relevance metrics."""
    faithfulness: float = 0.0
    answer_relevance: float = 0.0


class CitationMetricDetails(BaseModel):
    """Citation accuracy and coverage metrics."""
    accuracy: float = 0.0
    coverage: float = 0.0


class HallucinationMetricDetails(BaseModel):
    """Anti-hallucination ungrounded question rejection rate."""
    ungrounded_rejection_rate: float = 0.0


class LatencyMetricDetails(BaseModel):
    """Latency distribution metrics in milliseconds."""
    average_ms: float = 0.0
    median_ms: float = 0.0
    p95_ms: float = 0.0
    dense_avg_ms: float = 0.0
    bm25_avg_ms: float = 0.0
    rrf_avg_ms: float = 0.0
    rerank_avg_ms: float = 0.0
    llm_avg_ms: float = 0.0


class RetrieverComparisonItem(BaseModel):
    """Single entry comparing retriever pipeline configurations."""
    retriever_type: str
    precision_at_1: float = 0.0
    precision_at_3: float = 0.0
    precision_at_5: float = 0.0
    recall_at_1: float = 0.0
    recall_at_3: float = 0.0
    recall_at_5: float = 0.0
    page_hit_at_5: float = 0.0
    average_latency_ms: float = 0.0


class QuestionEvaluationResult(BaseModel):
    """Per-question detailed evaluation breakdown."""
    id: str
    category: str
    question: str
    expected_answer: str
    actual_answer: str
    retrieval_precision_at_5: float = 0.0
    retrieval_recall_at_5: float = 0.0
    page_hit_at_5: bool = False
    faithfulness_score: float = 0.0
    answer_relevance_score: float = 0.0
    citation_accuracy: float = 0.0
    is_ungrounded: bool = False
    correctly_rejected: bool = False
    latency_total_ms: float = 0.0


class EvaluationReport(BaseModel):
    """Complete aggregated evaluation benchmark report."""
    dataset: str
    questions_count: int
    retrieval: RetrievalMetricDetails
    generation: GenerationMetricDetails
    citations: CitationMetricDetails
    hallucination: HallucinationMetricDetails
    latency: LatencyMetricDetails
    category_breakdown: Optional[Dict[str, Dict[str, float]]] = None
    retriever_comparison: Optional[List[RetrieverComparisonItem]] = None
    per_question_results: Optional[List[QuestionEvaluationResult]] = None
    timestamp: str = ""


class EvaluationRunRequest(BaseModel):
    """Request payload to trigger an evaluation run via API."""
    dataset: str = "multi_doc_eval"
    top_k: int = 5
    include_per_question_results: bool = True
    include_ablation: bool = True
