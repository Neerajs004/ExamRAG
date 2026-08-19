from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
from app.core.logging import logger
from app.schemas.chat import ChatRequest, ChatResponse, ConversationHistoryResponse, MessageHistory, Citation, RetrievedChunkDebug
from app.rag.pipeline import RAGPipeline


class ChatService:
    """Service layer managing chat sessions, history context, and RAG pipeline query execution."""

    def __init__(self, rag_pipeline: RAGPipeline = None):
        self._conversations: Dict[str, List[MessageHistory]] = {}
        if rag_pipeline is None:
            try:
                from app.services.container import shared_rag_pipeline
                self.rag_pipeline = shared_rag_pipeline
            except ImportError:
                self.rag_pipeline = RAGPipeline()
        else:
            self.rag_pipeline = rag_pipeline

    async def ask_question(self, request: ChatRequest) -> ChatResponse:
        """Process chat query through RAG pipeline with history context handling."""
        conv_id = request.conversation_id or str(uuid.uuid4())
        
        if conv_id not in self._conversations:
            self._conversations[conv_id] = []

        # Convert recent conversation history for pipeline context
        history_list = [
            {"role": msg.role, "content": msg.content}
            for msg in self._conversations[conv_id][-6:]
        ]

        # Record incoming user message
        user_msg = MessageHistory(
            role="user",
            content=request.question,
            timestamp=datetime.utcnow()
        )
        self._conversations[conv_id].append(user_msg)

        # Execute RAG Pipeline
        rag_output = self.rag_pipeline.answer_question(
            question=request.question,
            conversation_id=conv_id,
            filters=request.filters,
            conversation_history=history_list
        )

        answer_text = rag_output["answer"]
        raw_sources = rag_output.get("sources", [])
        
        citations = [
            Citation(
                document_name=s.get("document_name", ""),
                page_number=s.get("page_number", 1),
                chunk_id=s.get("chunk_id", ""),
                section=s.get("section"),
                similarity_score=s.get("similarity_score"),
                rerank_score=s.get("rerank_score")
            )
            for s in raw_sources
        ]

        raw_debug_chunks = rag_output.get("retrieved_chunks", [])
        debug_chunks = [
            RetrievedChunkDebug(
                chunk_id=c.get("chunk_id", ""),
                document_name=c.get("document_name", ""),
                page_number=c.get("page_number", 1),
                text_snippet=c.get("text_snippet", ""),
                similarity_score=c.get("similarity_score", 0.0),
                rerank_score=c.get("rerank_score")
            )
            for c in raw_debug_chunks
        ]

        # Record assistant response message in conversation history
        assistant_msg = MessageHistory(
            role="assistant",
            content=answer_text,
            citations=citations,
            timestamp=datetime.utcnow()
        )
        self._conversations[conv_id].append(assistant_msg)

        return ChatResponse(
            conversation_id=conv_id,
            question=request.question,
            answer=answer_text,
            sources=citations,
            retrieved_chunks=debug_chunks,
            created_at=datetime.utcnow()
        )

    async def get_history(self, conversation_id: str) -> ConversationHistoryResponse:
        """Fetch chat message history for conversation ID."""
        messages = self._conversations.get(conversation_id, [])
        return ConversationHistoryResponse(
            conversation_id=conversation_id,
            messages=messages
        )
