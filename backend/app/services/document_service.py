from typing import List, Optional
from datetime import datetime
import uuid
from fastapi import HTTPException, status
from app.core.logging import logger
from app.schemas.document import DocumentUploadResponse, DocumentInfo, DocumentListResponse, DocumentChunk
from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker
from app.rag.embeddings import EmbeddingProvider
from app.rag.vector_store import VectorStoreAdapter
from app.rag.retriever import BM25Retriever


class DocumentService:
    """Service layer managing PDF upload, parsing, embedding generation, Qdrant vector indexing, BM25 indexing, and metadata."""

    def __init__(
        self,
        vector_store: VectorStoreAdapter = None,
        embedding_provider: EmbeddingProvider = None,
        bm25_retriever: BM25Retriever = None
    ):
        self._in_memory_docs: List[DocumentInfo] = []
        self._doc_chunks: dict = {}  # doc_id -> List[DocumentChunk]
        self.pdf_ingestor = PDFIngestor()
        self.text_chunker = TextChunker()
        self.embedding_provider = embedding_provider or EmbeddingProvider()
        if vector_store is None or bm25_retriever is None:
            try:
                from app.services.container import shared_vector_store, shared_bm25_retriever
                self.vector_store = vector_store or shared_vector_store
                self.bm25_retriever = bm25_retriever or shared_bm25_retriever
            except ImportError:
                self.vector_store = vector_store or VectorStoreAdapter()
                self.bm25_retriever = bm25_retriever or BM25Retriever()
        else:
            self.vector_store = vector_store
            self.bm25_retriever = bm25_retriever

    async def upload_and_process_pdf(self, file_name: str, file_bytes: bytes) -> DocumentUploadResponse:
        """Validate, parse, chunk, embed in batches, store vectors in Qdrant, index in BM25, and persist metadata."""
        # Duplicate PDF Check: Reject if document with same filename is already in database
        for doc in self._in_memory_docs:
            if doc.filename.lower() == file_name.lower():
                raise HTTPException(
                    status_code=400,
                    detail=f"PDF '{file_name}' is already in the database."
                )

        doc_id = str(uuid.uuid4())
        
        # Step 1: Extract pages
        pages_data, ingest_status, stats = self.pdf_ingestor.extract_from_bytes(file_bytes, filename=file_name)
        
        # Step 2: Smart chunking
        chunks: List[DocumentChunk] = self.text_chunker.chunk_pages(pages_data, document_id=doc_id, document_name=file_name)
        self._doc_chunks[doc_id] = chunks

        indexed_success = False
        indexing_error_msg = ""

        # Step 3 & 4: Generate embeddings, upsert to Qdrant & BM25 if text extractable
        if chunks and ingest_status == "TEXT_EXTRACTABLE":
            try:
                chunk_texts = [c.text for c in chunks]
                embeddings = self.embedding_provider.embed_documents(chunk_texts)
                self.vector_store.upsert_chunks(chunks, embeddings)
                
                # Update BM25 keyword index
                self.bm25_retriever.add_chunks(chunks)
                
                indexed_success = True
            except Exception as vec_err:
                logger.error(f"Vector/BM25 indexing failed for '{file_name}': {vec_err}")
                indexing_error_msg = f"Vector indexing failed: {str(vec_err)}"
                indexed_success = False
        elif ingest_status == "OCR_REQUIRED":
            indexing_error_msg = "Document flagged as scanned/low-text; OCR is required."

        # Step 5: Save metadata
        doc_info = DocumentInfo(
            document_id=doc_id,
            filename=file_name,
            file_size_bytes=len(file_bytes),
            page_count=stats["total_pages"],
            chunk_count=len(chunks),
            indexed=indexed_success,
            created_at=datetime.utcnow()
        )
        self._in_memory_docs.append(doc_info)
        
        if indexed_success:
            message = f"Document successfully parsed and indexed into {len(chunks)} vector & BM25 chunks."
        else:
            message = f"Document processed ({stats['total_pages']} pages, {len(chunks)} chunks), but indexing status is incomplete. {indexing_error_msg}"

        logger.info(f"Document upload finished: {file_name} (id={doc_id}, indexed={indexed_success})")
        return DocumentUploadResponse(
            document_id=doc_id,
            filename=file_name,
            file_size_bytes=len(file_bytes),
            page_count=stats["total_pages"],
            chunk_count=len(chunks),
            indexed=indexed_success,
            created_at=doc_info.created_at,
            message=message
        )

    async def list_documents(self) -> DocumentListResponse:
        """List all indexed documents and summary metrics."""
        total_chunks = sum(d.chunk_count for d in self._in_memory_docs)
        return DocumentListResponse(
            total_documents=len(self._in_memory_docs),
            total_chunks=total_chunks,
            documents=self._in_memory_docs
        )

    async def get_document(self, document_id: str) -> Optional[DocumentInfo]:
        """Fetch document metadata by ID."""
        for doc in self._in_memory_docs:
            if doc.document_id == document_id:
                return doc
        return None

    async def delete_document(self, document_id: str) -> bool:
        """Delete document metadata and remove vector & BM25 embeddings."""
        initial_count = len(self._in_memory_docs)
        self._in_memory_docs = [d for d in self._in_memory_docs if d.document_id != document_id]
        if document_id in self._doc_chunks:
            del self._doc_chunks[document_id]
        
        # Delete vectors from Qdrant and BM25 index
        try:
            self.vector_store.delete_document_vectors(document_id)
            self.bm25_retriever.remove_document_chunks(document_id)
        except Exception as e:
            logger.warning(f"Error deleting vectors for {document_id}: {e}")

        return len(self._in_memory_docs) < initial_count
