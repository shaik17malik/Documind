import hashlib
import hmac
import streamlit as st

from config.settings import (
    AUTH_ENABLED,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DEMO_PASSWORD,
    DEMO_USERNAME,
    EMBEDDING_MODEL,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    SIMILARITY_THRESHOLD,
    SUPPORTED_EMBEDDING_MODELS,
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

from components.chat_interface import render_chat_interface
from components.dashboard import render_dashboard
from components.document_library import render_document_library
from components.monitoring import render_monitoring
from components.sidebar import render_sidebar
from components.source_viewer import render_source_viewer
from components.upload_section import render_upload_section

st.set_page_config(
    page_title="DocuMind — Enterprise RAG Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    if "auth_enabled" not in st.session_state:
        st.session_state["auth_enabled"] = AUTH_ENABLED
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = not AUTH_ENABLED
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Dashboard"
    if "total_questions" not in st.session_state:
        st.session_state["total_questions"] = 0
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


def _render_login() -> None:
    st.markdown("## 🔐 DocuMind Enterprise Login")
    st.caption("Sign in to access your isolated document workspace.")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign In", type="primary")
        if submitted:
            expected_hash = hashlib.sha256(DEMO_PASSWORD.encode()).hexdigest()
            given_hash = hashlib.sha256(password.encode()).hexdigest()
            if username == DEMO_USERNAME and hmac.compare_digest(given_hash, expected_hash):
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("Invalid username or password.")


def _render_chat_history(memory: ConversationMemory) -> None:
    st.title("Chat History")
    if not memory.messages:
        st.info("No conversation history yet.")
        return
    for idx, msg in enumerate(memory.messages, start=1):
        role_label = "🧑 User" if msg.role == "user" else "🧠 DocuMind"
        with st.container(border=True):
            st.markdown(f"**{idx}. {role_label}**")
            st.markdown(msg.content)
            if msg.citations:
                st.caption("Sources: " + ", ".join(c["label"] for c in msg.citations))


def _render_settings() -> None:
    st.title("Settings / About")
    st.markdown("### Retrieval & Chunking Configuration")
    st.session_state["chunk_size"] = st.slider(
        "Chunk Size (characters)", 300, 2000, st.session_state["chunk_size"], 50
    )
    st.session_state["chunk_overlap"] = st.slider(
        "Chunk Overlap (characters)", 0, 500, st.session_state["chunk_overlap"], 25
    )
    st.session_state["top_k"] = st.slider(
        "Top-K Retrieved Chunks", 1, 15, st.session_state["top_k"], 1
    )
    st.session_state["similarity_threshold"] = st.slider(
        "Relevance Threshold", 0.0, 0.9, float(st.session_state["similarity_threshold"]), 0.05
    )

    st.divider()
    st.markdown("### Model Configuration")
    st.session_state["llm_provider"] = st.selectbox(
        "LLM Provider",
        ["gemini", "ollama"],
        index=0 if st.session_state["llm_provider"] == "gemini" else 1,
    )
    st.session_state["embedding_model"] = st.selectbox(
        "Embedding Model",
        SUPPORTED_EMBEDDING_MODELS,
        index=SUPPORTED_EMBEDDING_MODELS.index(st.session_state["embedding_model"])
        if st.session_state["embedding_model"] in SUPPORTED_EMBEDDING_MODELS
        else 0,
    )

    st.divider()
    st.markdown(
        "### About DocuMind\n"
        "**DocuMind — Enterprise Retrieval-Augmented Document Intelligence Assistant**\n\n"
        "- **Stack:** Python, Streamlit, PyMuPDF, python-docx, Sentence-Transformers, FAISS, BM25, Google Gemini / Ollama, psutil.\n"
        "- **Core Guarantee:** Every document-derived answer is grounded in retrieved chunks with explicit source & page citations."
    )


def main() -> None:
    _init_state()
    if not st.session_state["authenticated"]:
        _render_login()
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

    page = render_sidebar(
        doc_count=len(docs),
        chunk_count=vs.total_chunks,
        llm_status=llm.check_status(),
    )

    if page == "Dashboard":
        render_dashboard(
            documents=docs,
            total_chunks=vs.total_chunks,
            total_questions=st.session_state["total_questions"],
            last_status=st.session_state["last_status"],
        )
    elif page == "Upload Documents":
        render_upload_section(processor)
    elif page == "Document Library":
        render_document_library(processor)
    elif page == "AI Chat Assistant":
        render_chat_interface(rag_pipeline, st.session_state["memory"], docs)
    elif page == "Source References":
        render_source_viewer()
    elif page == "Chat History":
        _render_chat_history(st.session_state["memory"])
    elif page == "System Monitoring":
        render_monitoring(
            doc_count=len(docs),
            chunk_count=vs.total_chunks,
            total_questions=st.session_state["total_questions"],
            last_status=st.session_state["last_status"],
        )
    elif page == "Settings / About":
        _render_settings()


if __name__ == "__main__":
    main()
