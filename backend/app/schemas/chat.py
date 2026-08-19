from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, model_validator


class Citation(BaseModel):
    """Structured citation pointing to source document section."""
    document_name: str
    page_number: int
    chunk_id: str
    section: Optional[str] = None
    similarity_score: Optional[float] = None
    rerank_score: Optional[float] = None


class ChatRequest(BaseModel):
    """Incoming user chat query request."""
    question: Optional[str] = Field(None, min_length=2, description="User's query for ExamRAG")
    query: Optional[str] = Field(None, min_length=2, description="User's query for ExamRAG (alias)")
    conversation_id: Optional[str] = Field(None, description="Optional conversation context identifier")
    filters: Optional[dict] = Field(None, description="Metadata filtering criteria e.g. document_id")

    @model_validator(mode="after")
    def validate_question_or_query(self):
        if not self.question and not self.query:
            raise ValueError("Either 'question' or 'query' must be provided.")
        if not self.question:
            self.question = self.query
        return self


class RetrievedChunkDebug(BaseModel):
    """Detailed metadata of retrieved chunks for debugging/eval."""
    chunk_id: str
    document_name: str
    page_number: int
    text_snippet: str
    similarity_score: float
    rerank_score: Optional[float] = None


class ChatResponse(BaseModel):
    """Structured response from ExamRAG assistant."""
    conversation_id: str
    question: str
    answer: str
    sources: List[Citation]
    retrieved_chunks: Optional[List[RetrievedChunkDebug]] = None
    created_at: datetime


class MessageHistory(BaseModel):
    """Single chat history turn."""
    role: str
    content: str
    citations: Optional[List[Citation]] = None
    timestamp: datetime


class ConversationHistoryResponse(BaseModel):
    """Full conversation context response."""
    conversation_id: str
    messages: List[MessageHistory]
