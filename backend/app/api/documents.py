from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.schemas.document import DocumentUploadResponse, DocumentListResponse, DocumentInfo
from app.services.container import shared_document_service as document_service

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse, summary="Upload and ingest a PDF document")
async def upload_document(file: UploadFile = File(...)):
    """POST /api/documents/upload - Validate, parse, chunk, embed, and index PDF."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF documents are supported."
        )
    
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty."
        )

    return await document_service.upload_and_process_pdf(file.filename, contents)


@router.get("", response_model=DocumentListResponse, summary="List all indexed documents")
async def list_documents():
    """GET /api/documents - Retrieve list of indexed documents."""
    return await document_service.list_documents()


@router.get("/{document_id}", response_model=DocumentInfo, summary="Get document metadata by ID")
async def get_document(document_id: str):
    """GET /api/documents/{document_id} - Fetch single document info."""
    doc = await document_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return doc


@router.delete("/{document_id}", summary="Delete document by ID")
async def delete_document(document_id: str):
    """DELETE /api/documents/{document_id} - Remove document and embeddings."""
    success = await document_service.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found or already deleted.")
    return {"message": f"Document {document_id} successfully deleted."}
