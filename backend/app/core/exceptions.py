from fastapi import Request, status
from fastapi.responses import JSONResponse
from app.core.logging import logger


class ExamRAGException(Exception):
    """Base exception class for ExamRAG application errors."""

    def __init__(self, message: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR, details: dict = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class DocumentProcessingException(ExamRAGException):
    """Exception raised when PDF parsing or text processing fails."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, details=details)


class VectorStoreException(ExamRAGException):
    """Exception raised when Qdrant operation fails."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=status.HTTP_503_SERVICE_UNAVAILABLE, details=details)


class LLMProviderException(ExamRAGException):
    """Exception raised when LLM generation fails."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=status.HTTP_502_BAD_GATEWAY, details=details)


class ResourceNotFoundException(ExamRAGException):
    """Exception raised when requested resource is missing."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=status.HTTP_404_NOT_FOUND, details=details)


async def examrag_exception_handler(request: Request, exc: ExamRAGException) -> JSONResponse:
    """FastAPI exception handler for ExamRAG custom exceptions."""
    logger.error(f"Handled Exception [{exc.__class__.__name__}] on {request.url.path}: {exc.message} | Details: {exc.details}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details,
            "path": request.url.path
        }
    )
