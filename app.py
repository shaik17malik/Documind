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
from components.sidebar import inject_workspace_styles, render_sidebar
from components.source_viewer import render_source_viewer
from components.upload_section import render_upload_section

st.set_page_config(
    page_title="DocuMind | Document Intelligence",
    page_icon="DM",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    defaults = {
        "auth_enabled": AUTH_ENABLED,
        "authenticated": not AUTH_ENABLED,
        "current_page": "Dashboard",
        "total_questions": 0,
        "last_status": "Workspace ready",
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "top_k": TOP_K,
        "similarity_threshold": SIMILARITY_THRESHOLD,
        "embedding_model": EMBEDDING_MODEL,
        "llm_provider": LLM_PROVIDER,
        "memory": ConversationMemory(),
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


@st.cache_resource
def _get_backend(embedding_model: str):
    """Create retrieval services without loading the embedding model at startup."""
    embedding_service = EmbeddingService(model_name=embedding_model)
    vector_store = FaissVectorStore()
    keyword_retriever = BM25KeywordRetriever(vector_store.chunks)
    processor = DocumentProcessor(vector_store, embedding_service, keyword_retriever)
    retriever = HybridRetriever(vector_store, embedding_service, keyword_retriever)
    return embedding_service, vector_store, keyword_retriever, processor, retriever


def _render_login() -> None:
    inject_workspace_styles()
    st.markdown(
        """
        <div class="dm-eyebrow">DOCUMENT INTELLIGENCE WORKSPACE</div>
        <div class="dm-hero">
          <div class="dm-pill">DOCUMIND</div>
          <h1>Your documents, ready to be understood.</h1>
          <div class="dm-subtitle">Sign in to upload, organize, and search your document knowledge base.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    left, center, right = st.columns([1, 1.2, 1])
    with center:
        with st.container(border=True):
            st.markdown("### Welcome back")
            st.caption("Enter your workspace credentials to continue.")
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in to DocuMind", type="primary", use_container_width=True)
                if submitted:
                    expected_hash = hashlib.sha256(DEMO_PASSWORD.encode()).hexdigest()
                    given_hash = hashlib.sha256(password.encode()).hexdigest()
                    if username == DEMO_USERNAME and hmac.compare_digest(given_hash, expected_hash):
                        st.session_state["authenticated"] = True
                        st.rerun()
                    else:
                        st.error("The username or password is incorrect.")


def _render_chat_history(memory: ConversationMemory) -> None:
    st.markdown('<div class="dm-eyebrow">SAVED IN THIS SESSION</div>', unsafe_allow_html=True)
    st.title("Conversation history")
    st.markdown('<div class="dm-subtitle">Review questions and document-grounded answers from your current session.</div>', unsafe_allow_html=True)
    if not memory.messages:
        st.info("There are no conversations yet. Start by asking a question in the AI workspace.")
        if st.button("Open AI workspace", type="primary"):
            st.session_state["current_page"] = "AI Chat Assistant"
            st.rerun()
        return
    for idx, message in enumerate(memory.messages, start=1):
        role_label = "You" if message.role == "user" else "DocuMind"
        with st.container(border=True):
            st.caption(f"MESSAGE {idx} · {role_label.upper()}")
            st.markdown(message.content)
            if message.citations:
                st.caption("Sources: " + ", ".join(citation["label"] for citation in message.citations))


def _render_settings() -> None:
    st.markdown('<div class="dm-eyebrow">WORKSPACE PREFERENCES</div>', unsafe_allow_html=True)
    st.title("Settings")
    st.markdown('<div class="dm-subtitle">Configure document retrieval, chunking, and the language model used by the assistant.</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("### Retrieval and chunking")
        st.session_state["chunk_size"] = st.slider(
            "Chunk size (characters)", 300, 2000, st.session_state["chunk_size"], 50
        )
        st.session_state["chunk_overlap"] = st.slider(
            "Chunk overlap (characters)", 0, 500, st.session_state["chunk_overlap"], 25
        )
        st.session_state["top_k"] = st.slider(
            "Retrieved chunks per question", 1, 15, st.session_state["top_k"], 1
        )
        st.session_state["similarity_threshold"] = st.slider(
            "Relevance threshold", 0.0, 0.9,
            float(st.session_state["similarity_threshold"]), 0.05
        )

    with st.container(border=True):
        st.markdown("### AI model configuration")
        st.session_state["llm_provider"] = st.selectbox(
            "Language model provider",
            ["gemini", "ollama"],
            index=0 if st.session_state["llm_provider"] == "gemini" else 1,
        )
        selected_model = st.session_state["embedding_model"]
        st.session_state["embedding_model"] = st.selectbox(
            "Embedding model",
            SUPPORTED_EMBEDDING_MODELS,
            index=SUPPORTED_EMBEDDING_MODELS.index(selected_model)
            if selected_model in SUPPORTED_EMBEDDING_MODELS else 0,
        )
        if st.button("Apply embedding model change", use_container_width=True):
            _get_backend.clear()
            st.session_state["last_status"] = "Embedding model preference updated. The model will load when required."
            st.success(st.session_state["last_status"])
            st.rerun()

    with st.container(border=True):
        st.markdown("### About DocuMind")
        st.markdown(
            "**DocuMind — Enterprise Retrieval-Augmented Document Intelligence Assistant**"
        )
        st.caption(
            "Built with Python, Streamlit, PyMuPDF, python-docx, Sentence Transformers, "
            "FAISS, BM25, and Google Gemini or Ollama."
        )
        st.caption(
            "Answers are grounded in retrieved document passages and include source and page references."
        )


def main() -> None:
    _init_state()
    if not st.session_state["authenticated"]:
        _render_login()
        return

    _, vector_store, _, processor, retriever = _get_backend(st.session_state["embedding_model"])
    llm = LLMProvider(
        provider=st.session_state["llm_provider"],
        gemini_api_key=GEMINI_API_KEY,
        gemini_model=GEMINI_MODEL,
        ollama_base_url=OLLAMA_BASE_URL,
        ollama_model=OLLAMA_MODEL,
    )
    rag_pipeline = RAGPipeline(retriever=retriever, llm_provider=llm)
    documents = processor.list_documents()

    page = render_sidebar(
        doc_count=len(documents),
        chunk_count=vector_store.total_chunks,
        llm_status=llm.check_status(),
    )

    if page == "Dashboard":
        render_dashboard(
            documents=documents,
            total_chunks=vector_store.total_chunks,
            total_questions=st.session_state["total_questions"],
            last_status=st.session_state["last_status"],
        )
    elif page == "Upload Documents":
        render_upload_section(processor)
    elif page == "Document Library":
        render_document_library(processor)
    elif page == "AI Chat Assistant":
        render_chat_interface(rag_pipeline, st.session_state["memory"], documents)
    elif page == "Source References":
        render_source_viewer()
    elif page == "Chat History":
        _render_chat_history(st.session_state["memory"])
    elif page == "System Monitoring":
        render_monitoring(
            doc_count=len(documents),
            chunk_count=vector_store.total_chunks,
            total_questions=st.session_state["total_questions"],
            last_status=st.session_state["last_status"],
        )
    elif page == "Settings / About":
        _render_settings()


if __name__ == "__main__":
    main()
