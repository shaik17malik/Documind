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
    page_icon="📄",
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
    """Render the login screen using the same visual language as the workspace."""
    inject_workspace_styles()
    st.markdown(
        """
        <style>
        .stApp:has(.dm-login-marker) [data-testid="stMainBlockContainer"] {
          max-width: 1160px;
          padding-top: 2.6rem;
          padding-bottom: 3rem;
        }
        .dm-login-marker { display: none; }
        .dm-login-intro { padding: .9rem .55rem .9rem 0; }
        .dm-login-brand { display:flex; align-items:center; gap:12px; margin-bottom:3.1rem; }
        .dm-login-brand-icon {
          width:48px; height:48px; display:grid; place-items:center;
          border-radius:15px; background:#E8F4F1; font-size:25px;
        }
        .dm-login-brand-name { color:#183532; font-size:1.35rem; font-weight:800; line-height:1.1; }
        .dm-login-brand-caption { color:#71827E; font-size:.76rem; margin-top:5px; }
        .dm-login-copy { max-width:580px; }
        .dm-login-copy h1 {
          color:#183532 !important; font-size:clamp(2.25rem,4vw,3.35rem);
          line-height:1.08; letter-spacing:-.045em; margin:.95rem 0 1rem;
        }
        .dm-login-copy p { color:#71827E; font-size:1.05rem; line-height:1.75; max-width:540px; }
        .dm-login-features { display:grid; gap:14px; margin-top:2rem; max-width:540px; }
        .dm-login-feature { display:flex; align-items:flex-start; gap:13px; }
        .dm-login-feature-icon {
          flex:0 0 38px; width:38px; height:38px; display:grid; place-items:center;
          border-radius:12px; background:#E8F4F1; color:#0F655E; font-size:1.05rem;
        }
        .dm-login-feature-title { color:#193633; font-weight:750; font-size:.92rem; margin:1px 0 3px; }
        .dm-login-feature-text { color:#71827E; font-size:.82rem; line-height:1.5; }
        .dm-login-footnote { color:#87958F; font-size:.76rem; margin-top:2.3rem; }
        .stApp:has(.dm-login-marker) [data-testid="stVerticalBlockBorderWrapper"] {
          border:1px solid #E2EBE7 !important; border-radius:22px !important;
          background:#FFFFFF; box-shadow:0 16px 48px rgba(20,65,56,.07);
          padding:1.3rem 1.35rem;
        }
        .dm-login-card-heading { padding:.15rem .15rem 1rem; }
        .dm-login-card-heading h2 {
          color:#193633 !important; font-size:1.65rem; font-weight:780;
          letter-spacing:-.035em; margin:.9rem 0 .25rem;
        }
        .dm-login-card-heading p { color:#71827E; font-size:.88rem; margin:0; }
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] label {
          color:#36514B; font-size:.84rem; font-weight:650;
        }
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] input {
          min-height:2.85rem; border-radius:11px; border-color:#DCE7E2;
          background:#FBFDFC;
        }
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] input:focus {
          border-color:#147D73; box-shadow:0 0 0 1px #147D73;
        }
        .stApp:has(.dm-login-marker) [data-testid="stFormSubmitButton"] button {
          min-height:2.9rem; border-radius:11px; font-weight:750;
          background:#147D73; border-color:#147D73; color:#FFFFFF;
          margin-top:.3rem;
        }
        .stApp:has(.dm-login-marker) [data-testid="stFormSubmitButton"] button:hover {
          background:#0F655E; border-color:#0F655E;
        }
        .dm-login-card-footer {
          border-top:1px solid #E8EFEC; margin-top:1.1rem; padding-top:.9rem;
          color:#82918B; font-size:.76rem; text-align:center;
        }
        @media(max-width:760px) {
          .stApp:has(.dm-login-marker) [data-testid="stMainBlockContainer"] { padding-top:1rem; }
          .dm-login-intro { padding:0 .1rem .5rem; }
          .dm-login-brand { margin-bottom:1.5rem; }
          .dm-login-copy h1 { font-size:2.15rem; }
          .dm-login-features { margin-top:1.3rem; gap:10px; }
          .dm-login-footnote { margin-top:1.2rem; }
          .stApp:has(.dm-login-marker) [data-testid="stVerticalBlockBorderWrapper"] { padding:.8rem; }
        }
        </style>
        <span class="dm-login-marker"></span>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.12, 0.88], gap="large")
    with left:
        st.markdown(
            """
            <div class="dm-login-intro">
              <div class="dm-login-brand">
                <div class="dm-login-brand-icon">📄</div>
                <div>
                  <div class="dm-login-brand-name">DocuMind</div>
                  <div class="dm-login-brand-caption">Document intelligence workspace</div>
                </div>
              </div>
              <div class="dm-login-copy">
                <div class="dm-eyebrow">YOUR PAPERLESS AI WORKSPACE</div>
                <h1>Make every document easier to understand.</h1>
                <p>Bring your files together, ask questions in plain language, and explore the evidence behind every AI-generated answer.</p>
              </div>
              <div class="dm-login-features">
                <div class="dm-login-feature">
                  <div class="dm-login-feature-icon">▤</div>
                  <div><div class="dm-login-feature-title">One organized document vault</div>
                  <div class="dm-login-feature-text">Keep your PDF and Word documents in one searchable workspace.</div></div>
                </div>
                <div class="dm-login-feature">
                  <div class="dm-login-feature-icon">✦</div>
                  <div><div class="dm-login-feature-title">Ask questions naturally</div>
                  <div class="dm-login-feature-text">Find useful information with semantic and keyword search.</div></div>
                </div>
                <div class="dm-login-feature">
                  <div class="dm-login-feature-icon">⌕</div>
                  <div><div class="dm-login-feature-title">Verify answers with sources</div>
                  <div class="dm-login-feature-text">Inspect retrieved passages and document references alongside answers.</div></div>
                </div>
              </div>
              <div class="dm-login-footnote">A clearer, more connected way to work with your documents.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.container(border=True):
            st.markdown(
                """
                <div class="dm-login-card-heading">
                  <div class="dm-pill">SECURE WORKSPACE ACCESS</div>
                  <h2>Welcome back</h2>
                  <p>Sign in with your DocuMind workspace credentials.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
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
            st.markdown(
                '<div class="dm-login-card-footer">Your document workspace is waiting for you.</div>',
                unsafe_allow_html=True,
            )

def _render_chat_history(memory: ConversationMemory) -> None:
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">SAVED IN THIS SESSION</div>
          <h1>Conversation history</h1>
          <p>Review your questions, document-grounded answers, and the source references returned during this session.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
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
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">WORKSPACE PREFERENCES</div>
          <h1>Settings</h1>
          <p>Configure retrieval quality, document chunking, and the language model used by DocuMind.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
