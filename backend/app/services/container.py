"""App-level Singleton Dependency Container for ExamRAG."""

from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import BM25Retriever, DenseRetriever, HybridRetriever
from app.rag.embeddings import EmbeddingProvider
from app.rag.reranker import CrossEncoderReranker
from app.rag.llm import LLMProvider
from app.rag.pipeline import RAGPipeline
from app.services.document_service import DocumentService
from app.services.chat_service import ChatService

# Shared singleton instances across the entire application runtime
shared_vector_store = VectorStoreAdapter()
shared_bm25_retriever = BM25Retriever()
shared_embedding_provider = EmbeddingProvider()
shared_reranker = CrossEncoderReranker()
shared_llm_provider = LLMProvider()

shared_dense_retriever = DenseRetriever(
    vector_store=shared_vector_store,
    embedding_provider=shared_embedding_provider
)

shared_hybrid_retriever = HybridRetriever(
    dense_retriever=shared_dense_retriever,
    bm25_retriever=shared_bm25_retriever,
    reranker=shared_reranker
)

shared_rag_pipeline = RAGPipeline(
    retriever=shared_hybrid_retriever,
    llm_provider=shared_llm_provider
)

shared_document_service = DocumentService(
    vector_store=shared_vector_store,
    embedding_provider=shared_embedding_provider,
    bm25_retriever=shared_bm25_retriever
)

shared_chat_service = ChatService(
    rag_pipeline=shared_rag_pipeline
)
