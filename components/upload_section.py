import streamlit as st

from core.document_loader import DocumentLoadError
from core.document_processor import DocumentProcessor


def render_upload_section(processor: DocumentProcessor) -> None:
    """Render the paperless document intake and indexing workflow."""
    st.markdown('<div class="dm-eyebrow">BUILD YOUR KNOWLEDGE BASE</div>', unsafe_allow_html=True)
    st.title("Upload documents")
    st.markdown('<div class="dm-subtitle">Add PDF and Word documents. DocuMind extracts the content, creates searchable chunks, and indexes them for retrieval.</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown('<div style="font-size:1.1rem;font-weight:750;color:#183532;margin-bottom:.25rem">📤 Add files to your workspace</div><div class="dm-muted">Supported formats: PDF and DOCX · You can select multiple files at once.</div>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader(
            "Choose files",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            help="Upload PDF or DOCX documents. Duplicate files are automatically detected.",
        )
        st.caption("Documents are processed into text chunks and indexed with FAISS semantic search and BM25 keyword search.")

    if uploaded_files:
        st.markdown(f"**{len(uploaded_files)} file(s) selected**")
        for item in uploaded_files:
            st.caption(f"📄 {item.name} · {item.size / 1024:.0f} KB")
        if st.button("Process and index files", type="primary", use_container_width=True):
            progress_bar = st.progress(0.0)
            status_text = st.empty()
            success_count = 0
            for idx, uploaded in enumerate(uploaded_files):
                file_bytes = uploaded.read()

                def _cb(msg: str, frac: float) -> None:
                    overall = (idx + frac) / len(uploaded_files)
                    progress_bar.progress(min(1.0, overall))
                    status_text.info(msg)

                try:
                    record = processor.ingest_file(
                        filename=uploaded.name,
                        file_bytes=file_bytes,
                        chunk_size=st.session_state.get("chunk_size", 800),
                        chunk_overlap=st.session_state.get("chunk_overlap", 150),
                        progress_callback=_cb,
                    )
                    pages_info = f"{record['total_pages']} pages" if record["total_pages"] is not None else "Word document"
                    st.success(f"{record['doc_name']} indexed · {pages_info} · {record['chunk_count']} chunks")
                    success_count += 1
                except DocumentLoadError as exc:
                    st.error(f"{uploaded.name}: {exc}")
                except Exception as exc:
                    st.error(f"Unexpected error processing {uploaded.name}: {exc}")
            progress_bar.progress(1.0)
            status_text.success(f"Completed: {success_count} of {len(uploaded_files)} file(s) indexed.")
            st.session_state["last_status"] = f"Indexed {success_count}/{len(uploaded_files)} uploaded file(s)."
            st.rerun()
