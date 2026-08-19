import sys
import os
import json
import fitz  # PyMuPDF

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app
from app.rag.ingestion import PDFIngestor
from app.rag.chunking import TextChunker


def create_mock_rrb_notification_pdf() -> bytes:
    """Generate a realistic mock RRB Junior Engineer Notification PDF for verification."""
    doc = fitz.open()

    # Page 1: Important Dates & Overview
    page1 = doc.new_page()
    page1.insert_text(
        (50, 50),
        "GOVERNMENT OF INDIA - MINISTRY OF RAILWAYS\n"
        "RAILWAY RECRUITMENT BOARDS (RRB)\n"
        "CENTRALIZED EMPLOYMENT NOTICE (CEN) No. 03/2026\n\n"
        "1. IMPORTANT DATES\n"
        "Opening Date of Online Application: 01.09.2026\n"
        "Closing Date for Submission of Application: 30.09.2026\n"
        "Dates for Computer Based Test (CBT-1): November 2026\n\n"
        "Applications are invited from eligible candidates for Junior Engineer (JE) posts."
    )

    # Page 2: Vacancies & Age Limit
    page2 = doc.new_page()
    page2.insert_text(
        (50, 50),
        "2. VACANCIES\n"
        "Total Vacancies: 7,951 posts across 21 Railway Recruitment Boards.\n\n"
        "3. ELIGIBILITY CRITERIA\n"
        "3.1 AGE LIMIT\n"
        "Minimum Age: 18 years. Maximum Age: 33 years as on 01.01.2026.\n"
        "Upper age relaxation: SC/ST - 5 years, OBC-NCL - 3 years.\n\n"
        "3.2 EDUCATIONAL QUALIFICATION\n"
        "Three years Diploma in Civil / Mechanical / Electrical / Electronics Engineering."
    )

    # Page 3: Application Fee & Examination Pattern
    page3 = doc.new_page()
    page3.insert_text(
        (50, 50),
        "4. APPLICATION FEE\n"
        "For all candidates except exempted categories: Rs. 500/-\n"
        "For SC / ST / Ex-Servicemen / Female candidates: Rs. 250/-\n\n"
        "5. SELECTION PROCESS & EXAM PATTERN\n"
        "Selection will be based on CBT-1, CBT-2, Document Verification, and Medical Examination.\n"
        "CBT-1 will consist of 100 Objective Type Questions (Duration: 90 minutes)."
    )

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def run_phase2_verification():
    print("=== ExamRAG Phase 2 End-to-End Ingestion Verification ===")

    # 1. Health Endpoint Check
    client = TestClient(app)
    health_res = client.get("/api/health")
    assert health_res.status_code == 200, "Health check failed"
    print(f"[PASS] GET /api/health: {health_res.json()}")

    # 2. Ingest Sample PDF
    pdf_bytes = create_mock_rrb_notification_pdf()
    filename = "RRB_JE_Notification_2026.pdf"

    ingestor = PDFIngestor()
    pages_data, status, stats = ingestor.extract_from_bytes(pdf_bytes, filename=filename)

    chunker = TextChunker(chunk_size=200, chunk_overlap=40)
    chunks = chunker.chunk_pages(pages_data, document_id="rrb_doc_001", document_name=filename)

    print("\n--- PDF INGESTION RESULTS ---")
    print(f"File Name:              {filename}")
    print(f"Extraction Status:      {status}")
    print(f"Number of Pages:        {stats['total_pages']}")
    print(f"Total Extracted Chars:  {stats['total_characters']}")
    print(f"Number of Chunks:       {len(chunks)}")

    print("\n--- SAMPLE CHUNK METADATA ---")
    sample_chunk = chunks[0]
    print(json.dumps({
        "chunk_id": sample_chunk.chunk_id,
        "document_id": sample_chunk.metadata.document_id,
        "document_name": sample_chunk.metadata.document_name,
        "page_number": sample_chunk.metadata.page_number,
        "source_type": sample_chunk.metadata.source_type,
        "section": sample_chunk.metadata.section,
        "text_snippet": sample_chunk.text[:120] + "..."
    }, indent=2))

    # 3. Test FastAPI Upload Endpoint
    files = {"file": (filename, pdf_bytes, "application/pdf")}
    upload_res = client.post("/api/documents/upload", files=files)
    assert upload_res.status_code == 200, f"Upload API failed: {upload_res.text}"
    print("\n[PASS] POST /api/documents/upload Response:")
    print(f"       {upload_res.json()}")

    print("\nPhase 2 end-to-end verification completed successfully with 0 errors!")


if __name__ == "__main__":
    run_phase2_verification()
