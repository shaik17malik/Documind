import html
import streamlit as st

from config.settings import SUPPORTED_EMBEDDING_MODELS


def render_settings_page(llm_status: tuple[bool, str]) -> None:
    """Render the Settings page for retrieval, chunking, embeddings, and LLM backends."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">Settings</h1>'
        '<p class="dm-page-sub">Configure chunking, hybrid retrieval thresholds, embedding models, and LLM inference backends.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        with st.container(border=True):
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
            st.caption("Changes to retrieval parameters apply immediately. Re-index in Document Vault after changing chunk size.")

    with col_b:
        with st.container(border=True):
            st.markdown("### Model & Provider Configuration")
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

            ok, status_msg = llm_status
            dot = "#22C55E" if ok else "#F59E0B"
            bg = "#F0FDF4" if ok else "#FFFBEB"
            border = "#BBF7D0" if ok else "#FDE68A"
            fg = "#166534" if ok else "#92400E"
            st.markdown(
                f'<div style="margin-top:0.4rem;margin-bottom:0.8rem;padding:0.55rem 0.8rem;background:{bg};border:1px solid {border};border-radius:11px;display:flex;align-items:center;gap:0.5rem;">'
                f'<span class="dm-dot" style="background:{dot};"></span>'
                f'<span style="font-size:0.8rem;font-weight:600;color:{fg};">{html.escape(status_msg)}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            st.divider()
            st.markdown(
                "### About DocuMind\n"
                "**DocuMind — Enterprise Document Intelligence Workspace**\n\n"
                "- **Stack:** Python, Streamlit, PyMuPDF, python-docx, Sentence-Transformers, FAISS, BM25, Google Gemini / Ollama, psutil.\n"
                "- **Grounding Guarantee:** Every answer is grounded strictly in retrieved document chunks with explicit source and page citations."
            )
