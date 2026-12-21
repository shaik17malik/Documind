from functools import lru_cache
from typing import List

import numpy as np

from config.settings import EMBEDDING_MODEL


@lru_cache(maxsize=2)
def _load_model(model_name: str):
    """Load the SentenceTransformer model only when embeddings are first requested."""
    # Keep the heavyweight PyTorch/SentenceTransformer imports out of dashboard startup.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


class EmbeddingService:
    """Generates L2-normalized embeddings for semantic search."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model_name = model_name

    @property
    def model(self):
        return _load_model(self.model_name)

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """Embed a list of texts into normalized float32 numpy array."""
        if not texts:
            return np.empty((0, 0), dtype=np.float32)
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return np.asarray(embeddings, dtype=np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a single query string into a (1, dim) normalized float32 array."""
        if self.model_name.startswith("BAAI/bge"):
            query = f"Represent this sentence for searching relevant passages: {query}"
        vectors = self.model.encode(
            [query],
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return np.asarray(vectors, dtype=np.float32)
