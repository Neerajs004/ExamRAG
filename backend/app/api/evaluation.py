from fastapi import APIRouter, HTTPException
from app.schemas.evaluation import EvaluationRunRequest, EvaluationReport
from app.services.evaluation_service import EvaluationService

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])
eval_service = EvaluationService()


@router.post("/run", response_model=EvaluationReport)
async def run_rag_evaluation(request: EvaluationRunRequest):
    """Trigger automated RAG evaluation dataset benchmark run."""
    try:
        report = eval_service.run_evaluation(
            dataset_name=request.dataset,
            top_k=request.top_k,
            include_per_question=request.include_per_question_results,
            include_ablation=request.include_ablation
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation run failed: {str(e)}")
