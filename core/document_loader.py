import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import fitz  # PyMuPDF
from docx import Document as DocxDocument

from config.settings import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB


@dataclass
class ExtractedPage:
    """Represents extracted text from a single PDF page or Word document."""
    doc_id: str
    doc_name: str
    file_type: str
    page_number: Optional[int]  # None for Word documents where page numbers are unavailable
    text: str


class DocumentLoadError(Exception):
    """Raised when a document cannot be validated or extracted."""


def compute_file_hash(file_bytes: bytes) -> str:
    """Compute SHA-256 hash of file bytes for duplicate detection."""
    return hashlib.sha256(file_bytes).hexdigest()


def sanitize_filename(filename: str) -> str:
    """Prevent path traversal by keeping only the base filename and safe characters."""
    base = Path(filename).name
    sanitized = re.sub(r"[^\w\-. ]", "_", base).strip()
    if not sanitized:
        raise DocumentLoadError("Invalid filename.")
    return sanitized


def validate_file(filename: str, file_bytes: bytes) -> Tuple[str, str]:
    """Validate file extension and size. Returns (sanitized_name, extension)."""
    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise DocumentLoadError(
            f"Unsupported file type '{ext}'. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
        )
    if not file_bytes:
        raise DocumentLoadError(f"File '{safe_name}' is empty (0 bytes).")
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise DocumentLoadError(
            f"File '{safe_name}' ({size_mb:.1f} MB) exceeds the {MAX_FILE_SIZE_MB} MB limit."
        )
    return safe_name, ext


def clean_text(text: str) -> str:
    """Clean excessive whitespace and control characters while preserving paragraph breaks."""
    if not text:
        return ""
    # Remove null bytes and non-printable control chars except newline/tab
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    # Normalize spaces/tabs on each line
    text = re.sub(r"[ \t]+", " ", text)
    # Collapse 3+ newlines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf(file_path: Path, doc_id: str, doc_name: str) -> Tuple[List[ExtractedPage], int]:
    """Extract text page-by-page from a PDF using PyMuPDF.

    Returns (list of ExtractedPage, total_pages).
    """
    try:
        doc = fitz.open(str(file_path))
    except Exception as exc:
        raise DocumentLoadError(f"Could not open PDF '{doc_name}': {exc}") from exc

    try:
        if doc.is_encrypted:
            raise DocumentLoadError(
                f"PDF '{doc_name}' is password-protected/encrypted and cannot be processed."
            )
        total_pages = len(doc)
        if total_pages == 0:
            raise DocumentLoadError(f"PDF '{doc_name}' contains 0 pages.")

        pages: List[ExtractedPage] = []
        for idx in range(total_pages):
            page = doc[idx]
            raw_text = page.get_text("text") or ""
            cleaned = clean_text(raw_text)
            if cleaned:
                pages.append(
                    ExtractedPage(
                        doc_id=doc_id,
                        doc_name=doc_name,
                        file_type="pdf",
                        page_number=idx + 1,
                        text=cleaned,
                    )
                )

        if not pages:
            raise DocumentLoadError(
                f"PDF '{doc_name}' has no extractable text (it may be a scanned image PDF)."
            )
        return pages, total_pages
    finally:
        doc.close()


def extract_docx(file_path: Path, doc_id: str, doc_name: str) -> Tuple[List[ExtractedPage], Optional[int]]:
    """Extract text from a .docx file while preserving paragraphs and tables.

    Word documents do not have fixed page numbers in .docx XML, so page_number is None.
    """
    try:
        doc = DocxDocument(str(file_path))
    except Exception as exc:
        raise DocumentLoadError(f"Could not open Word document '{doc_name}': {exc}") from exc

    parts: List[str] = []
    for para in doc.paragraphs:
        txt = para.text.strip()
        if txt:
            parts.append(txt)

    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                parts.append(" | ".join(row_cells))

    combined = clean_text("\n\n".join(parts))
    if not combined:
        raise DocumentLoadError(f"Word document '{doc_name}' contains no extractable text.")

    return [
        ExtractedPage(
            doc_id=doc_id,
            doc_name=doc_name,
            file_type="docx",
            page_number=None,
            text=combined,
        )
    ], None


def load_document(file_path: Path, doc_id: str, doc_name: str, ext: str) -> Tuple[List[ExtractedPage], Optional[int]]:
    """Dispatch document extraction based on validated extension."""
    if ext == ".pdf":
        return extract_pdf(file_path, doc_id, doc_name)
    if ext == ".docx":
        return extract_docx(file_path, doc_id, doc_name)
    raise DocumentLoadError(f"Unsupported extension '{ext}'.")
