import re
from typing import List, Optional, Tuple

from rank_bm25 import BM25Okapi

from core.chunking import DocumentChunk


def tokenize(text: str) -> List[str]:
    """Simple lowercase alphanumeric tokenizer for BM25."""
    return re.findall(r"\b\w+\b", text.lower())


class BM25KeywordRetriever:
    """BM25 keyword-based retriever over indexed DocumentChunks."""

    def __init__(self, chunks: Optional[List[DocumentChunk]] = None):
        self.chunks: List[DocumentChunk] = []
        self.bm25: Optional[BM25Okapi] = None
        if chunks:
            self.build_index(chunks)

    def build_index(self, chunks: List[DocumentChunk]) -> None:
        """Build or rebuild BM25 index from chunks."""
        self.chunks = list(chunks)
        if not self.chunks:
            self.bm25 = None
            return
        tokenized_corpus = [tokenize(c.text) for c in self.chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)

    def search(
        self,
        query: str,
        top_k: int = 5,
        doc_ids_filter: Optional[List[str]] = None,
    ) -> List[Tuple[DocumentChunk, float]]:
        """Search chunks using BM25 and return normalized (chunk, score) pairs."""
        if self.bm25 is None or not self.chunks:
            return []

        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        raw_scores = self.bm25.get_scores(query_tokens)
        max_score = float(max(raw_scores)) if len(raw_scores) > 0 else 0.0
        if max_score <= 0:
            return []

        scored: List[Tuple[DocumentChunk, float]] = []
        for chunk, score in zip(self.chunks, raw_scores):
            if score <= 0:
                continue
            if doc_ids_filter and chunk.doc_id not in doc_ids_filter:
                continue
            norm_score = float(score) / max_score
            scored.append((chunk, norm_score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]
