from dataclasses import dataclass
from typing import Dict, List, Optional

from config.settings import BM25_WEIGHT, SEMANTIC_WEIGHT, SIMILARITY_THRESHOLD, TOP_K
from core.chunking import DocumentChunk
from core.embeddings import EmbeddingService
from core.keyword_retriever import BM25KeywordRetriever
from core.vector_store import FaissVectorStore


@dataclass
class RetrievedChunk:
    chunk: DocumentChunk
    hybrid_score: float
    semantic_score: float
    keyword_score: float


class HybridRetriever:
    """Combines FAISS semantic search and BM25 keyword search with deduplication and thresholding."""

    def __init__(
        self,
        vector_store: FaissVectorStore,
        embedding_service: EmbeddingService,
        keyword_retriever: BM25KeywordRetriever,
        semantic_weight: float = SEMANTIC_WEIGHT,
        bm25_weight: float = BM25_WEIGHT,
    ):
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.keyword_retriever = keyword_retriever
        self.semantic_weight = semantic_weight
        self.bm25_weight = bm25_weight

    def retrieve(
        self,
        query: str,
        top_k: int = TOP_K,
        threshold: float = SIMILARITY_THRESHOLD,
        doc_ids_filter: Optional[List[str]] = None,
    ) -> List[RetrievedChunk]:
        """Run hybrid retrieval, deduplicate by chunk_id, filter by threshold, and rank."""
        if not query.strip() or self.vector_store.total_chunks == 0:
            return []

        candidate_k = max(top_k * 2, 10)
        query_vec = self.embedding_service.embed_query(query)
        sem_results = self.vector_store.search(
            query_vec, top_k=candidate_k, doc_ids_filter=doc_ids_filter
        )
        kw_results = self.keyword_retriever.search(
            query, top_k=candidate_k, doc_ids_filter=doc_ids_filter
        )

        merged: Dict[str, RetrievedChunk] = {}

        for chunk, sem_score in sem_results:
            merged[chunk.chunk_id] = RetrievedChunk(
                chunk=chunk,
                hybrid_score=0.0,
                semantic_score=max(0.0, float(sem_score)),
                keyword_score=0.0,
            )

        for chunk, kw_score in kw_results:
            if chunk.chunk_id in merged:
                merged[chunk.chunk_id].keyword_score = max(0.0, float(kw_score))
            else:
                merged[chunk.chunk_id] = RetrievedChunk(
                    chunk=chunk,
                    hybrid_score=0.0,
                    semantic_score=0.0,
                    keyword_score=max(0.0, float(kw_score)),
                )

        ranked: List[RetrievedChunk] = []
        for item in merged.values():
            item.hybrid_score = (
                self.semantic_weight * item.semantic_score
                + self.bm25_weight * item.keyword_score
            )
            if item.hybrid_score >= threshold or item.semantic_score >= threshold:
                ranked.append(item)

        ranked.sort(key=lambda x: x.hybrid_score, reverse=True)
        return ranked[:top_k]
