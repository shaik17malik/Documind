from dataclasses import dataclass
from typing import Dict, List, Optional

from core.hybrid_retriever import RetrievedChunk


@dataclass
class Citation:
    doc_name: str
    page_number: Optional[int]
    file_type: str
    snippet: str
    hybrid_score: float
    semantic_score: float
    keyword_score: float

    def format_label(self) -> str:
        if self.page_number is not None:
            return f"[Source: {self.doc_name}, Page: {self.page_number}]"
        return f"[Source: {self.doc_name}, Page: N/A (Word Document)]"


def build_citations(retrieved_chunks: List[RetrievedChunk]) -> List[Citation]:
    """Convert retrieved chunks into deduplicated, structured Citation objects."""
    seen = set()
    citations: List[Citation] = []
    for item in retrieved_chunks:
        c = item.chunk
        key = (c.doc_name, c.page_number, c.chunk_id)
        if key in seen:
            continue
        seen.add(key)
        citations.append(
            Citation(
                doc_name=c.doc_name,
                page_number=c.page_number,
                file_type=c.file_type,
                snippet=c.text,
                hybrid_score=item.hybrid_score,
                semantic_score=item.semantic_score,
                keyword_score=item.keyword_score,
            )
        )
    return citations


def format_context_for_prompt(retrieved_chunks: List[RetrievedChunk]) -> str:
    """Format retrieved chunks with explicit source and page headers for the LLM."""
    blocks: List[str] = []
    for idx, item in enumerate(retrieved_chunks, start=1):
        c = item.chunk
        page_str = f"Page {c.page_number}" if c.page_number is not None else "Page N/A (Word Document)"
        blocks.append(
            f"--- Evidence [{idx}] | Document: {c.doc_name} | {page_str} ---\n{c.text}"
        )
    return "\n\n".join(blocks)
