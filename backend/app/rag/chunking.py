import re
from typing import List, Dict, Any, Optional
from app.config import settings
from app.schemas.document import DocumentChunk, DocumentChunkMetadata
from app.core.logging import logger

# Regex patterns for detecting government exam notification headings
SECTION_HEADING_PATTERNS = [
    r"^(?:\d+\.|\d+\.\d+|\([a-z0-9]+\))\s+[A-Z0-9\s\,\-\:\(\)]{3,60}$",  # "1. IMPORTANT DATES", "3.1 AGE LIMIT"
    r"^(?:SECTION|NOTE|PARA|ANNEXURE|APPENDIX)\s+[A-Z0-9\s\:\-]{2,50}$", # "SECTION 1", "ANNEXURE A"
    r"^[A-Z\s\:\-\,]{4,50}$"  # "ELIGIBILITY CONDITIONS", "APPLICATION FEE"
]


def detect_section_heading(text_line: str) -> Optional[str]:
    """Detect if a text line is a section heading in exam documents."""
    line = text_line.strip()
    if not line or len(line) > 80:
        return None

    for pattern in SECTION_HEADING_PATTERNS:
        if re.match(pattern, line):
            return line

    return None


class TextChunker:
    """Paragraph-aware & section-aware text chunking engine."""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None, min_chunk_size: int = None):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        self.min_chunk_size = min_chunk_size or settings.MIN_CHUNK_SIZE

    def chunk_pages(
        self,
        pages: List[Dict[str, Any]],
        document_id: str,
        document_name: str
    ) -> List[DocumentChunk]:
        """Chunk page text preserving page numbers, section titles, and paragraph boundaries.
        
        Args:
            pages: List of dicts with page_number, text, character_count
            document_id: Unique document ID
            document_name: Original file name
            
        Returns:
            List of DocumentChunk Pydantic objects containing metadata.
        """
        chunks: List[DocumentChunk] = []
        current_section = "General"
        chunk_counter = 0

        for page in pages:
            page_number = page.get("page_number", 1)
            page_text = page.get("text", "")

            if not page_text.strip():
                continue

            # Split page text into paragraphs
            paragraphs = page_text.split("\n\n")

            current_chunk_text = ""
            
            for para in paragraphs:
                para = para.strip()
                if not para:
                    continue

                # Check if first line of paragraph is a section heading
                lines = para.split("\n")
                possible_heading = detect_section_heading(lines[0])
                if possible_heading:
                    current_section = possible_heading

                # If adding paragraph exceeds chunk size and current chunk is non-empty
                if len(current_chunk_text) + len(para) + 2 > self.chunk_size and len(current_chunk_text) >= self.min_chunk_size:
                    chunk_id = f"{document_id}_p{page_number}_c{chunk_counter}"
                    metadata = DocumentChunkMetadata(
                        document_id=document_id,
                        document_name=document_name,
                        page_number=page_number,
                        chunk_id=chunk_id,
                        source_type="pdf",
                        section=current_section
                    )
                    chunks.append(DocumentChunk(
                        chunk_id=chunk_id,
                        text=current_chunk_text.strip(),
                        metadata=metadata
                    ))
                    chunk_counter += 1

                    # Apply overlap: retain trailing tail of previous chunk
                    if self.chunk_overlap > 0 and len(current_chunk_text) > self.chunk_overlap:
                        current_chunk_text = current_chunk_text[-self.chunk_overlap:] + "\n\n" + para
                    else:
                        current_chunk_text = para
                else:
                    if current_chunk_text:
                        current_chunk_text += "\n\n" + para
                    else:
                        current_chunk_text = para

            # Flush remaining chunk on page
            if current_chunk_text.strip() and len(current_chunk_text.strip()) >= self.min_chunk_size:
                chunk_id = f"{document_id}_p{page_number}_c{chunk_counter}"
                metadata = DocumentChunkMetadata(
                    document_id=document_id,
                    document_name=document_name,
                    page_number=page_number,
                    chunk_id=chunk_id,
                    source_type="pdf",
                    section=current_section
                )
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    text=current_chunk_text.strip(),
                    metadata=metadata
                ))
                chunk_counter += 1

        logger.info(f"Chunked '{document_name}' into {len(chunks)} chunks (chunk_size={self.chunk_size}, overlap={self.chunk_overlap})")
        return chunks
