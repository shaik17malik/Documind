from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

from langchain_text_splitters import RecursiveCharacterTextSplitter

from config.settings import CHUNK_OVERLAP, CHUNK_SIZE
from core.document_loader import ExtractedPage


@dataclass
class DocumentChunk:
    """A single text chunk with full source and page metadata."""
    chunk_id: str
    doc_id: str
    doc_name: str
    file_type: str
    page_number: Optional[int]
    chunk_index: int
    text: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocumentChunk":
        return cls(**data)


def chunk_pages(
    pages: List[ExtractedPage],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> List[DocumentChunk]:
    """Split extracted pages into overlapping chunks while preserving page-level metadata."""
    if chunk_overlap >= chunk_size:
        chunk_overlap = max(0, chunk_size // 4)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: List[DocumentChunk] = []
    global_idx = 0

    for page in pages:
        splits = splitter.split_text(page.text)
        for split_text in splits:
            cleaned = split_text.strip()
            if not cleaned:
                continue
            page_tag = f"p{page.page_number}" if page.page_number is not None else "docx"
            chunk_id = f"{page.doc_id}_{page_tag}_{global_idx}"
            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    doc_id=page.doc_id,
                    doc_name=page.doc_name,
                    file_type=page.file_type,
                    page_number=page.page_number,
                    chunk_index=global_idx,
                    text=cleaned,
                )
            )
            global_idx += 1

    return chunks
