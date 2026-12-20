import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np

from config.settings import INDEXES_DIR, METADATA_DIR
from core.chunking import DocumentChunk


class FaissVectorStore:
    """Persistent FAISS vector store using Inner Product (cosine similarity on normalized vectors)."""

    def __init__(
        self,
        index_dir: Path = INDEXES_DIR,
        metadata_dir: Path = METADATA_DIR,
    ):
        self.index_dir = Path(index_dir)
        self.metadata_dir = Path(metadata_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)

        self.index_path = self.index_dir / "documind.faiss"
        self.chunks_path = self.metadata_dir / "chunks.json"

        self.index: Optional[faiss.IndexFlatIP] = None
        self.chunks: List[DocumentChunk] = []
        self.load()

    def load(self) -> None:
        """Load persisted FAISS index and chunk metadata if they exist."""
        if self.chunks_path.exists():
            with open(self.chunks_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            self.chunks = [DocumentChunk.from_dict(item) for item in raw]
        else:
            self.chunks = []

        if self.index_path.exists() and self.chunks:
            self.index = faiss.read_index(str(self.index_path))
        else:
            self.index = None

    def save(self) -> None:
        """Persist FAISS index and chunk metadata to disk."""
        with open(self.chunks_path, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in self.chunks], f, ensure_ascii=False, indent=2)

        if self.index is not None and self.index.ntotal > 0:
            faiss.write_index(self.index, str(self.index_path))
        elif self.index_path.exists():
            self.index_path.unlink()

    def add_chunks(self, chunks: List[DocumentChunk], embeddings: np.ndarray) -> None:
        """Add new chunks and their normalized embeddings to the store."""
        if not chunks or embeddings.size == 0:
            return
        dim = embeddings.shape[1]
        if self.index is None:
            self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings)
        self.chunks.extend(chunks)
        self.save()

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        doc_ids_filter: Optional[List[str]] = None,
    ) -> List[Tuple[DocumentChunk, float]]:
        """Search FAISS index and return (DocumentChunk, similarity_score) pairs."""
        if self.index is None or self.index.ntotal == 0 or not self.chunks:
            return []

        search_k = min(self.index.ntotal, max(top_k * 3, top_k)) if doc_ids_filter else min(self.index.ntotal, top_k)
        scores, indices = self.index.search(query_embedding, search_k)

        results: List[Tuple[DocumentChunk, float]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunks):
                continue
            chunk = self.chunks[idx]
            if doc_ids_filter and chunk.doc_id not in doc_ids_filter:
                continue
            results.append((chunk, float(score)))
            if len(results) >= top_k:
                break
        return results

    def delete_document(self, doc_id: str, embedding_service=None) -> int:
        """Remove all chunks belonging to doc_id and rebuild the FAISS index."""
        remaining = [c for c in self.chunks if c.doc_id != doc_id]
        removed_count = len(self.chunks) - len(remaining)
        if removed_count == 0:
            return 0

        self.chunks = remaining
        if not self.chunks:
            self.index = None
            self.save()
            return removed_count

        if embedding_service is not None:
            texts = [c.text for c in self.chunks]
            embeddings = embedding_service.embed_texts(texts)
            dim = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dim)
            self.index.add(embeddings)
        else:
            self.index = None
        self.save()
        return removed_count

    def clear(self) -> None:
        """Clear all chunks and index."""
        self.chunks = []
        self.index = None
        self.save()

    @property
    def total_chunks(self) -> int:
        return len(self.chunks)
