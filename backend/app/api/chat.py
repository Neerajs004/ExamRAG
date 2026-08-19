from fastapi import APIRouter
from app.schemas.chat import ChatRequest, ChatResponse, ConversationHistoryResponse
from app.services.container import shared_chat_service as chat_service

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse, summary="Send question to ExamRAG assistant")
async def chat_query(request: ChatRequest):
    """POST /api/chat - Query ExamRAG RAG pipeline with optional conversation context."""
    return await chat_service.ask_question(request)


@router.get("/{conversation_id}", response_model=ConversationHistoryResponse, summary="Get conversation history")
async def get_conversation_history(conversation_id: str):
    """GET /api/chat/{conversation_id} - Retrieve chat history turns."""
    return await chat_service.get_history(conversation_id)
