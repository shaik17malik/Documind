import streamlit as st

from config.settings import (
    AUTH_ENABLED,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DEMO_USERNAME,
    EMBEDDING_MODEL,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    SIMILARITY_THRESHOLD,
    TOP_K,
)
from core.document_processor import DocumentProcessor
from core.embeddings import EmbeddingService
from core.hybrid_retriever import HybridRetriever
from core.keyword_retriever import BM25KeywordRetriever
from core.llm_provider import LLMProvider
from core.memory import ConversationMemory
from core.rag_pipeline import RAGPipeline
from core.vector_store import FaissVectorStore

from components.chat_history import render_chat_history
from components.chat_interface import render_chat_interface
from components.dashboard import render_dashboard
from components.document_library import render_document_library
from components.login import render_login_page
from components.monitoring import render_monitoring
from components.settings_page import render_settings_page
from components.sidebar import render_sidebar
from components.source_viewer import render_source_viewer
from components.styles import inject_global_styles, render_top_header
from components.upload_section import render_upload_section

st.set_page_config(
    page_title="DocuMind — Document Intelligence Workspace",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    if "auth_enabled" not in st.session_state:
        st.session_state["auth_enabled"] = AUTH_ENABLED
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = not AUTH_ENABLED
    if "current_user" not in st.session_state:
        st.session_state["current_user"] = DEMO_USERNAME
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Dashboard"
    if "last_status" not in st.session_state:
        st.session_state["last_status"] = "Ready"
    if "chunk_size" not in st.session_state:
        st.session_state["chunk_size"] = CHUNK_SIZE
    if "chunk_overlap" not in st.session_state:
        st.session_state["chunk_overlap"] = CHUNK_OVERLAP
    if "top_k" not in st.session_state:
        st.session_state["top_k"] = TOP_K
    if "similarity_threshold" not in st.session_state:
        st.session_state["similarity_threshold"] = SIMILARITY_THRESHOLD
    if "embedding_model" not in st.session_state:
        st.session_state["embedding_model"] = EMBEDDING_MODEL
    if "llm_provider" not in st.session_state:
        st.session_state["llm_provider"] = LLM_PROVIDER
    if "memory" not in st.session_state:
        st.session_state["memory"] = ConversationMemory()


@st.cache_resource
def _get_backend(embedding_model: str):
    emb = EmbeddingService(model_name=embedding_model)
    vs = FaissVectorStore()
    kw = BM25KeywordRetriever(vs.chunks)
    proc = DocumentProcessor(vs, emb, kw)
    ret = HybridRetriever(vs, emb, kw)
    return emb, vs, kw, proc, ret


def main() -> None:
    inject_global_styles()
    _init_state()

    if not st.session_state["authenticated"]:
        render_login_page()
        return

    _, vs, _, processor, retriever = _get_backend(st.session_state["embedding_model"])
    llm = LLMProvider(
        provider=st.session_state["llm_provider"],
        gemini_api_key=GEMINI_API_KEY,
        gemini_model=GEMINI_MODEL,
        ollama_base_url=OLLAMA_BASE_URL,
        ollama_model=OLLAMA_MODEL,
    )
    rag_pipeline = RAGPipeline(retriever=retriever, llm_provider=llm)
    docs = processor.list_documents()
    llm_status = llm.check_status()
    activity_events = processor.activity_logger.get_events(limit=20)
    persisted_questions = processor.activity_logger.get_total_questions()
    total_questions = max(persisted_questions, st.session_state.get("total_questions", 0))
    st.session_state["total_questions"] = total_questions

    page = render_sidebar(
        doc_count=len(docs),
        chunk_count=vs.total_chunks,
        llm_status=llm_status,
    )

    search_query = render_top_header(
        recent_events=activity_events,
        llm_status=llm_status,
    )
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    if page == "Dashboard":
        render_dashboard(
            documents=docs,
            processor=processor,
            total_chunks=vs.total_chunks,
            total_questions=total_questions,
            activity_events=activity_events,
            search_query=search_query,
        )
    elif page == "Document Vault":
        render_document_library(processor, search_query=search_query)
    elif page == "Upload Documents":
        render_upload_section(processor)
    elif page == "AI Workspace":
        render_chat_interface(rag_pipeline, st.session_state["memory"], docs, processor=processor)
    elif page == "Source Explorer":
        render_source_viewer()
    elif page == "Conversation History":
        render_chat_history(st.session_state["memory"])
    elif page == "Analytics":
        render_monitoring(
            doc_count=len(docs),
            chunk_count=vs.total_chunks,
            total_questions=total_questions,
            last_status=st.session_state["last_status"],
            documents=docs,
            activity_events=activity_events,
        )
    elif page == "Settings":
        render_settings_page(llm_status=llm_status)


if __name__ == "__main__":
    main()
