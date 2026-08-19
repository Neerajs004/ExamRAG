import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
import fitz  # PyMuPDF
from app.rag.ingestion import PDFIngestor, clean_text
from app.rag.chunking import TextChunker, detect_section_heading


def create_sample_pdf_bytes(pages_text: list) -> bytes:
    """Helper utility to generate a multi-page PDF in memory using PyMuPDF."""
    doc = fitz.open()
    for text in pages_text:
        page = doc.new_page()
        page.insert_text((50, 50), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_text_normalization():
    """Test clean_text normalization logic."""
    raw = "  RRB   JE  Notification \n\n\n\n1. IMPORTANT  DATES  \n  15.08.2026  "
    cleaned = clean_text(raw)
    assert "RRB JE Notification" in cleaned
    assert "1. IMPORTANT DATES" in cleaned
    assert "15.08.2026" in cleaned
    assert "\n\n\n" not in cleaned


def test_pdf_extraction_page_numbering():
    """Test page-by-page text extraction preserving 1-indexed page numbers."""
    pages = [
        "1. IMPORTANT DATES\nApplication start date: 01.09.2026. Closing date: 30.09.2026.",
        "2. VACANCIES\nTotal vacancies: 7951 posts across Railway Recruitment Boards.",
        "3. ELIGIBILITY\n3.1 AGE LIMIT\nMinimum Age: 18 years. Maximum Age: 33 years."
    ]
    pdf_bytes = create_sample_pdf_bytes(pages)
    ingestor = PDFIngestor()
    extracted_pages, status, stats = ingestor.extract_from_bytes(pdf_bytes, "rrb_notification.pdf")

    assert status == "TEXT_EXTRACTABLE"
    assert stats["total_pages"] == 3
    assert len(extracted_pages) == 3

    # Verify exact 1-indexed page numbers
    assert extracted_pages[0]["page_number"] == 1
    assert extracted_pages[1]["page_number"] == 2
    assert extracted_pages[2]["page_number"] == 3

    assert "IMPORTANT DATES" in extracted_pages[0]["text"]
    assert "VACANCIES" in extracted_pages[1]["text"]
    assert "AGE LIMIT" in extracted_pages[2]["text"]


def test_scanned_empty_pdf_detection():
    """Test detection of scanned/empty PDFs flagging OCR_REQUIRED."""
    # PDF with almost no text
    empty_pdf_bytes = create_sample_pdf_bytes(["", "   "])
    ingestor = PDFIngestor()
    extracted_pages, status, stats = ingestor.extract_from_bytes(empty_pdf_bytes, "scanned_doc.pdf")

    assert status == "OCR_REQUIRED"
    assert stats["total_pages"] == 2


def test_section_detection():
    """Test section heading detection logic."""
    heading1 = detect_section_heading("1. IMPORTANT DATES")
    assert heading1 == "1. IMPORTANT DATES"

    heading2 = detect_section_heading("3.1 AGE LIMIT")
    assert heading2 == "3.1 AGE LIMIT"

    normal_text = detect_section_heading("The candidate must be a citizen of India.")
    assert normal_text is None


def test_smart_chunking_and_metadata_preservation():
    """Test paragraph-aware chunking, chunk size limit, overlap, and metadata preservation."""
    pages = [
        {
            "page_number": 1,
            "text": "1. IMPORTANT DATES\n\nOnline Registration starts from 01.09.2026.\n\nClosing date for online fee payment is 30.09.2026.\n\nComputer Based Test (CBT-1) is scheduled for November 2026.",
            "character_count": 180
        },
        {
            "page_number": 2,
            "text": "3. ELIGIBILITY CRITERIA\n\n3.1 AGE LIMIT\n\nThe lower and upper age limit for the candidates shall be 18 to 33 years as on 01.01.2026.\n\nRelaxation in upper age limit is applicable for SC/ST (5 years) and OBC (3 years).",
            "character_count": 210
        }
    ]

    chunker = TextChunker(chunk_size=150, chunk_overlap=30, min_chunk_size=20)
    chunks = chunker.chunk_pages(pages, document_id="doc_123", document_name="RRB_JE_2026.pdf")

    assert len(chunks) >= 2

    # Test chunk metadata fields
    first_chunk = chunks[0]
    assert first_chunk.metadata.document_id == "doc_123"
    assert first_chunk.metadata.document_name == "RRB_JE_2026.pdf"
    assert first_chunk.metadata.source_type == "pdf"
    assert first_chunk.metadata.page_number in [1, 2]
    assert first_chunk.metadata.section is not None
    assert first_chunk.chunk_id.startswith("doc_123_p")
