import streamlit as st

from components.styles import navigate_to
from core.document_loader import DocumentLoadError
from core.document_processor import DocumentProcessor


def render_upload_section(processor: DocumentProcessor) -> None:
    """Render the multi-file upload and ingestion interface."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">Upload Documents</h1>'
        '<p class="dm-page-sub">Ingest multi-page PDFs and Word (.docx) documents into the hybrid FAISS + BM25 index.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    col_main, col_info = st.columns([2.25, 1.05], gap="medium")

    with col_main:
        with st.container(border=True):
            uploaded_files = st.file_uploader(
                "Choose PDF or Word files",
                type=["pdf", "docx"],
                accept_multiple_files=True,
                help="Large PDFs (100+ pages) are supported. Duplicate files are automatically detected.",
            )

            chunk_size = st.session_state.get("chunk_size", 800)
            chunk_overlap = st.session_state.get("chunk_overlap", 150)

            if uploaded_files:
                st.caption(f"{len(uploaded_files)} file(s) staged for ingestion.")
                if st.button("Process & Index Uploaded Files", icon=":material/upload:", type="primary", key="upload_process_btn"):
                    progress_bar = st.progress(0.0)
                    status_text = st.empty()

                    success_count = 0
                    for idx, uploaded in enumerate(uploaded_files):
                        file_bytes = uploaded.read()

                        def _cb(msg: str, frac: float) -> None:
                            overall = (idx + frac) / len(uploaded_files)
                            progress_bar.progress(min(1.0, overall))
                            status_text.text(msg)

                        try:
                            record = processor.ingest_file(
                                filename=uploaded.name,
                                file_bytes=file_bytes,
                                chunk_size=chunk_size,
                                chunk_overlap=chunk_overlap,
                                progress_callback=_cb,
                            )
                            pages_info = (
                                f"{record['total_pages']} pages"
                                if record["total_pages"] is not None
                                else "Word document"
                            )
                            st.success(
                                f"**{record['doc_name']}** indexed ({pages_info}, {record['chunk_count']} chunks)."
                            )
                            success_count += 1
                        except DocumentLoadError as exc:
                            st.error(f"**{uploaded.name}**: {exc}")
                        except Exception as exc:
                            st.error(f"Unexpected error processing **{uploaded.name}**: {exc}")

                    progress_bar.progress(1.0)
                    status_text.text(f"Finished: {success_count}/{len(uploaded_files)} file(s) indexed.")
                    st.session_state["last_status"] = (
                        f"Indexed {success_count}/{len(uploaded_files)} uploaded file(s)."
                    )

                    if success_count > 0:
                        b1, b2 = st.columns(2)
                        with b1:
                            if st.button("Open Document Vault", use_container_width=True, key="up_goto_vault"):
                                navigate_to("Document Vault")
                                st.rerun()
                        with b2:
                            if st.button("Ask Questions in AI Workspace", type="primary", use_container_width=True, key="up_goto_ai"):
                                navigate_to("AI Workspace")
                                st.rerun()
            else:
                st.caption("Select one or more `.pdf` or `.docx` files above to begin extraction and indexing.")

    with col_info:
        with st.container(border=True):
            st.markdown('<div style="font-size:0.95rem;font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Ingestion Pipeline</div>', unsafe_allow_html=True)
            st.markdown(
                f"- **Supported Formats:** `.pdf`, `.docx`\n"
                f"- **Max File Size:** 100 MB per file\n"
                f"- **Deduplication:** SHA-256 hash check\n"
                f"- **Chunk Size:** `{chunk_size}` chars\n"
                f"- **Chunk Overlap:** `{chunk_overlap}` chars\n"
                f"- **Vector Index:** FAISS + BM25 Hybrid"
            )
            st.divider()
            if st.button("Adjust Chunking Settings", icon=":material/settings:", use_container_width=True, key="up_goto_settings"):
                navigate_to("Settings")
                st.rerun()
