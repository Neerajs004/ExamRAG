import io
import re
import unicodedata
from typing import List, Dict, Any, Tuple, Optional
import fitz  # PyMuPDF
from app.core.logging import logger
from app.core.exceptions import DocumentProcessingException


def clean_text(text: str) -> str:
    """Clean and normalize extracted PDF text while preserving critical exam details.
    
    Preserves: dates, numbers, percentages, marks, section names, and headings.
    Removes: non-printable control chars, excessive whitespace, repeated blank lines, ligatures.
    """
    if not text:
        return ""

    # Normalize unicode characters (NFC normalization)
    text = unicodedata.normalize("NFC", text)

    # Replace common ligature substitutions if present
    text = text.replace("\uf0b7", "• ").replace("\u2022", "• ")
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")

    # Remove non-printable control characters except standard line breaks and tabs
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)

    # Normalize horizontal spaces (multiple spaces/tabs to a single space)
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines (more than 2 newlines to 2 newlines)
    text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)

    # Clean up whitespace around newlines
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(lines)

    return text.strip()


class OCRStubInterface:
    """Clean OCR interface stub for scanned PDFs requiring Optical Character Recognition."""

    def __init__(self, enabled: bool = False):
        self.enabled = enabled

    def perform_ocr(self, page_image_bytes: bytes) -> str:
        """Stub method for OCR fallback execution (e.g. pytesseract / EasyOCR / PaddleOCR)."""
        if not self.enabled:
            logger.info("OCR stub invoked: OCR is currently disabled.")
            return ""
        # Future OCR implementation goes here
        return ""


class PDFIngestor:
    """High-performance PyMuPDF PDF parser preserving 1-indexed page numbers."""

    def __init__(self, min_chars_per_page: int = 20):
        self.min_chars_per_page = min_chars_per_page
        self.ocr_stub = OCRStubInterface(enabled=False)

    def extract_from_bytes(self, file_bytes: bytes, filename: str) -> Tuple[List[Dict[str, Any]], str, Dict[str, Any]]:
        """Safely extract text page by page from PDF raw bytes.
        
        Returns:
            Tuple of (pages_data, extraction_status, stats)
            pages_data: List of dicts with keys: page_number (1-indexed), text, character_count
            extraction_status: "TEXT_EXTRACTABLE" or "OCR_REQUIRED"
            stats: Dict with total_pages, total_characters, unreadable_pages
        """
        if not file_bytes:
            raise DocumentProcessingException(f"Failed to process '{filename}': File buffer is empty.")

        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
        except Exception as e:
            logger.error(f"PyMuPDF failed to open document '{filename}': {e}")
            raise DocumentProcessingException(f"Invalid or corrupted PDF file '{filename}': {str(e)}")

        if doc.is_encrypted:
            logger.warning(f"Document '{filename}' is encrypted/password-protected.")
            raise DocumentProcessingException(f"PDF document '{filename}' is encrypted or password-protected.")

        pages_data: List[Dict[str, Any]] = []
        total_chars = 0
        low_text_page_count = 0
        unreadable_pages = 0

        for page_idx in range(len(doc)):
            page_number = page_idx + 1  # Preserve exact 1-indexed page numbers
            try:
                page = doc.load_page(page_idx)
                raw_text = page.get_text("text") or ""
                cleaned = clean_text(raw_text)
                char_count = len(cleaned)

                if char_count < self.min_chars_per_page:
                    low_text_page_count += 1

                total_chars += char_count
                pages_data.append({
                    "page_number": page_number,
                    "text": cleaned,
                    "character_count": char_count
                })
            except Exception as page_err:
                logger.error(f"Error reading page {page_number} in '{filename}': {page_err}")
                unreadable_pages += 1
                pages_data.append({
                    "page_number": page_number,
                    "text": "",
                    "character_count": 0
                })

        doc.close()

        # Determine scanned vs text-extractable status
        avg_chars = (total_chars / len(pages_data)) if pages_data else 0
        if len(pages_data) == 0 or (avg_chars < self.min_chars_per_page and low_text_page_count > len(pages_data) * 0.8):
            extraction_status = "OCR_REQUIRED"
            logger.warning(f"PDF '{filename}' flagged as OCR_REQUIRED (low extractable text).")
        else:
            extraction_status = "TEXT_EXTRACTABLE"

        stats = {
            "total_pages": len(pages_data),
            "total_characters": total_chars,
            "unreadable_pages": unreadable_pages,
            "status": extraction_status
        }

        logger.info(f"Ingested '{filename}': {len(pages_data)} pages, {total_chars} chars, status={extraction_status}")
        return pages_data, extraction_status, stats

    def extract_from_path(self, file_path: str) -> Tuple[List[Dict[str, Any]], str, Dict[str, Any]]:
        """Safely extract text from PDF file path."""
        with open(file_path, "rb") as f:
            return self.extract_from_bytes(f.read(), filename=file_path)
