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
from components.sidebar import inject_workspace_styles, render_sidebar, render_topbar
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
    """Render a secure login screen matching DocuMind's blue enterprise workspace."""
    inject_workspace_styles()
    st.markdown(
        """
        <style>
        .stApp:has(.dm-login-marker) [data-testid="stMainBlockContainer"] {
          max-width: 1180px; padding-top: 2.3rem; padding-bottom: 3rem;
        }
        .dm-login-marker { display:none; }
        .dm-login-layout { min-height: 650px; }
        .dm-login-brand { display:flex; align-items:center; gap:12px; margin:0 0 3.6rem; }
        .dm-login-brand-icon {
          display:grid; place-items:center; width:48px; height:48px;
          border-radius:15px; background:linear-gradient(145deg,#DCEBFF,#EAEAFF);
          color:#2563EB; font-size:25px;
        }
        .dm-login-brand-name { color:#17243C; font-size:1.35rem; font-weight:850; line-height:1.05; }
        .dm-login-brand-caption { color:#8290A5; font-size:.73rem; margin-top:5px; }
        .dm-login-welcome { max-width:590px; padding:1.1rem .3rem; }
        .dm-login-welcome h1 {
          color:#17243C !important; font-size:clamp(2.4rem,4.4vw,3.65rem);
          line-height:1.07; letter-spacing:-.055em; margin:.65rem 0 1.05rem;
        }
        .dm-login-welcome p { color:#71809A; font-size:1rem; line-height:1.75; max-width:520px; }
        .dm-login-feature-list { display:grid; gap:17px; margin-top:2.4rem; max-width:510px; }
        .dm-login-feature { display:flex; align-items:flex-start; gap:13px; }
        .dm-login-feature-icon {
          display:grid; place-items:center; width:38px; height:38px; flex:0 0 38px;
          border-radius:12px; background:#EAF1FF; color:#2863C9; font-size:1.05rem;
        }
        .dm-login-feature-title { color:#243650; font-weight:760; font-size:.88rem; margin:1px 0 3px; }
        .dm-login-feature-text { color:#8190A5; font-size:.78rem; line-height:1.5; }
        .dm-login-card {
          border:1px solid #E4EAF4; border-radius:21px; background:#FFFFFF;
          padding:2rem 2.05rem; box-shadow:0 15px 48px rgba(38,70,130,.09);
          margin-top:1.1rem;
        }
        .dm-login-card-heading { margin-bottom:1.4rem; }
        .stApp:has(.dm-login-marker) [data-testid="stVerticalBlockBorderWrapper"] {
          border:1px solid #E4EAF4 !important; border-radius:21px !important;
          background:#FFFFFF !important; padding:1.7rem 1.8rem;
          box-shadow:0 15px 48px rgba(38,70,130,.09);
        }
        .dm-login-card-heading h2 {
          color:#17243C !important; font-size:1.7rem; font-weight:820;
          letter-spacing:-.04em; margin:.9rem 0 .3rem;
        }
        .dm-login-card-heading p { color:#7A879B; font-size:.84rem; margin:0; line-height:1.55; }
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] label {
          color:#465873; font-size:.8rem; font-weight:700;
        }
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] input {
          min-height:2.9rem; border-radius:10px; border:1px solid #DFE6F1;
          background:#FBFCFF; color:#1D2D48;
        }
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] input:focus {
          border-color:#5B8FEA; box-shadow:0 0 0 1px #5B8FEA;
        }
        .stApp:has(.dm-login-marker) [data-testid="stFormSubmitButton"] button {
          min-height:2.95rem; border-radius:10px; font-weight:780;
          background:#2563EB; border-color:#2563EB; color:#FFFFFF; margin-top:.5rem;
        }
        .stApp:has(.dm-login-marker) [data-testid="stFormSubmitButton"] button:hover {
          background:#174BB8; border-color:#174BB8;
        }
        .dm-login-footer {
          border-top:1px solid #EDF0F6; margin-top:1.15rem; padding-top:.9rem;
          color:#94A0B2; font-size:.71rem; text-align:center;
        }
        .dm-login-security { display:flex; justify-content:center; gap:7px; align-items:center; color:#8794A8; font-size:.7rem; margin-top:1rem; }
        @media(max-width:850px) {
          .stApp:has(.dm-login-marker) [data-testid="stMainBlockContainer"] { padding:1rem .9rem 2rem; }
          .dm-login-brand { margin-bottom:1.4rem; }
          .dm-login-welcome h1 { font-size:2.25rem; }
          .dm-login-feature-list { margin-top:1.3rem; gap:11px; }
          .dm-login-card { padding:1.3rem; margin-top:.5rem; }
        }

        /* Matching Modern Enterprise login treatment. */
        .stApp:has(.dm-login-marker),.stApp:has(.dm-login-marker) [data-testid="stAppViewContainer"] {background:linear-gradient(135deg,#F5F8FE 0%,#EDF3FF 100%)!important;}
        .stApp:has(.dm-login-marker) [data-testid="stMainBlockContainer"] {max-width:1240px!important;padding-top:2.1rem!important;}
        .dm-login-brand-icon {background:linear-gradient(145deg,#E4F0FF,#DCE7FF)!important;color:#245FE5!important;border:1px solid #D8E5FB;box-shadow:0 5px 15px rgba(36,95,229,.08);}
        .dm-login-brand-name {color:#192A45!important;letter-spacing:-.035em;}
        .dm-login-welcome h1 {color:#192A45!important;letter-spacing:-.055em!important;}
        .dm-login-welcome p {color:#687991!important;}
        .dm-login-feature-icon {background:#EAF1FF!important;color:#245FE5!important;border:1px solid #DCE8FF;}
        .dm-login-card-heading h2 {color:#192A45!important;}
        .stApp:has(.dm-login-marker) [data-testid="stVerticalBlockBorderWrapper"] {border:1px solid #E2E9F4!important;border-radius:17px!important;box-shadow:0 14px 42px rgba(35,65,120,.075)!important;}
        .stApp:has(.dm-login-marker) [data-testid="stTextInput"] input {background:#FBFCFF!important;border-color:#DFE6F0!important;border-radius:9px!important;}
        .stApp:has(.dm-login-marker) [data-testid="stFormSubmitButton"] button {background:#245FE5!important;border-color:#245FE5!important;border-radius:9px!important;box-shadow:0 5px 13px rgba(36,95,229,.16)!important;}
        @media(max-width:850px){.stApp:has(.dm-login-marker) [data-testid="stMainBlockContainer"]{padding:1rem .85rem 2rem!important;}.dm-login-welcome h1{font-size:2.2rem!important;}}

        </style>
        <span class="dm-login-marker"></span>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.08, 0.92], gap="large")
    with left:
        st.markdown(
            """
            <div class="dm-login-welcome">
              <div class="dm-login-brand">
                <div class="dm-login-brand-icon">✦</div>
                <div>
                  <div class="dm-login-brand-name">DocuMind</div>
                  <div class="dm-login-brand-caption">Enterprise document intelligence</div>
                </div>
              </div>
              <div class="dm-eyebrow">YOUR KNOWLEDGE, CONNECTED</div>
              <h1>Make your knowledge work smarter.</h1>
              <p>Bring your PDF and Word documents into one secure workspace. Search naturally, get AI-assisted answers, and verify every response with its source evidence.</p>
              <div class="dm-login-feature-list">
                <div class="dm-login-feature">
                  <div class="dm-login-feature-icon">▤</div>
                  <div><div class="dm-login-feature-title">One searchable knowledge base</div>
                  <div class="dm-login-feature-text">Organize your uploaded documents and keep their content ready for retrieval.</div></div>
                </div>
                <div class="dm-login-feature">
                  <div class="dm-login-feature-icon">✦</div>
                  <div><div class="dm-login-feature-title">Ask questions with AI</div>
                  <div class="dm-login-feature-text">Use hybrid semantic and keyword search to find relevant information.</div></div>
                </div>
                <div class="dm-login-feature">
                  <div class="dm-login-feature-icon">⌕</div>
                  <div><div class="dm-login-feature-title">Trace every answer to its source</div>
                  <div class="dm-login-feature-text">Review document citations and the retrieved passages behind AI responses.</div></div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.container(border=True):
            st.markdown(
                """
                <div class="dm-login-card-heading">
                  <span class="dm-pill">SECURE WORKSPACE ACCESS</span>
                  <h2>Welcome back</h2>
                  <p>Sign in to continue to your DocuMind knowledge base.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in to DocuMind  →", type="primary", use_container_width=True)
                if submitted:
                    expected_hash = hashlib.sha256(DEMO_PASSWORD.encode()).hexdigest()
                    given_hash = hashlib.sha256(password.encode()).hexdigest()
                    if username == DEMO_USERNAME and hmac.compare_digest(given_hash, expected_hash):
                        st.session_state["authenticated"] = True
                        st.rerun()
                    else:
                        st.error("The username or password is incorrect.")
            st.markdown(
                """
                <div class="dm-login-footer">DocuMind · Document intelligence workspace</div>
                <div class="dm-login-security">◈  Your workspace session is protected</div>
                """,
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
    render_topbar()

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
