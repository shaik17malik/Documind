import time
from dataclasses import dataclass
from typing import List, Optional

from config.settings import SIMILARITY_THRESHOLD, TOP_K
from core.citations import Citation, build_citations, format_context_for_prompt
from core.hybrid_retriever import HybridRetriever
from core.llm_provider import LLMProvider, LLMProviderError
from core.memory import ConversationMemory

SYSTEM_PROMPT = """You are DocuMind, an Enterprise Retrieval-Augmented Document Intelligence Assistant.
Answer the user's question STRICTLY using the provided document evidence below.

Rules:
1. Only state facts that are directly supported by the provided evidence.
2. Always cite sources inline using the exact format: [Source: <document_name>, Page: <page_number>] for PDFs, or [Source: <document_name>, Page: N/A (Word Document)] for Word documents.
3. Never invent citations, page numbers, or facts not present in the evidence.
4. If the provided evidence does not contain enough information to answer the question, respond clearly: "I could not find sufficient supporting information for this question in the uploaded documents."
5. Clearly distinguish direct document statements from brief summaries.
"""

INSUFFICIENT_EVIDENCE_MSG = (
    "I could not find sufficient supporting information for this question in the uploaded documents."
)


@dataclass
class RAGResponse:
    answer: str
    citations: List[Citation]
    retrieval_time_ms: float
    generation_time_ms: float
    total_time_ms: float
    error: Optional[str] = None


class RAGPipeline:
    """End-to-end RAG pipeline: query -> hybrid retrieval -> grounded LLM generation -> citations."""

    def __init__(self, retriever: HybridRetriever, llm_provider: LLMProvider):
        self.retriever = retriever
        self.llm_provider = llm_provider

    def answer_question(
        self,
        question: str,
        memory: Optional[ConversationMemory] = None,
        top_k: int = TOP_K,
        threshold: float = SIMILARITY_THRESHOLD,
        doc_ids_filter: Optional[List[str]] = None,
    ) -> RAGResponse:
        t0 = time.perf_counter()

        retrieval_query = memory.build_retrieval_query(question) if memory else question
        retrieved = self.retriever.retrieve(
            query=retrieval_query,
            top_k=top_k,
            threshold=threshold,
            doc_ids_filter=doc_ids_filter,
        )
        t1 = time.perf_counter()
        retrieval_ms = (t1 - t0) * 1000.0

        if not retrieved:
            total_ms = (time.perf_counter() - t0) * 1000.0
            return RAGResponse(
                answer=INSUFFICIENT_EVIDENCE_MSG,
                citations=[],
                retrieval_time_ms=retrieval_ms,
                generation_time_ms=0.0,
                total_time_ms=total_ms,
            )

        context_block = format_context_for_prompt(retrieved)
        history_block = memory.get_recent_history_text() if memory else ""
        history_section = f"Conversation History:\n{history_block}\n\n" if history_block else ""

        user_prompt = (
            f"{history_section}"
            f"Document Evidence:\n{context_block}\n\n"
            f"Current Question: {question}\n\n"
            f"Provide a clear, accurate, well-structured answer with inline citations."
        )

        t2 = time.perf_counter()
        try:
            answer = self.llm_provider.generate(SYSTEM_PROMPT, user_prompt)
            gen_ms = (time.perf_counter() - t2) * 1000.0
            citations = build_citations(retrieved)
            total_ms = (time.perf_counter() - t0) * 1000.0
            return RAGResponse(
                answer=answer,
                citations=citations,
                retrieval_time_ms=retrieval_ms,
                generation_time_ms=gen_ms,
                total_time_ms=total_ms,
            )
        except LLMProviderError as exc:
            gen_ms = (time.perf_counter() - t2) * 1000.0
            total_ms = (time.perf_counter() - t0) * 1000.0
            return RAGResponse(
                answer=f"⚠️ **LLM Provider Error:** {exc}",
                citations=build_citations(retrieved),
                retrieval_time_ms=retrieval_ms,
                generation_time_ms=gen_ms,
                total_time_ms=total_ms,
                error=str(exc),
            )
