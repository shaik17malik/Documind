import streamlit as st

from core.document_loader import DocumentLoadError
from core.document_processor import DocumentProcessor


def render_upload_section(processor: DocumentProcessor) -> None:
    """Render the multi-file upload and ingestion interface."""
    st.title("Upload Documents")
    st.markdown("Upload one or more **PDF** (`.pdf`) or **Word** (`.docx`) documents for indexing.")

    uploaded_files = st.file_uploader(
        "Choose PDF or Word files",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        help="Large PDFs (100+ pages) are supported. Duplicate files are automatically detected.",
    )

    chunk_size = st.session_state.get("chunk_size", 800)
    chunk_overlap = st.session_state.get("chunk_overlap", 150)

    if uploaded_files:
        if st.button("🚀 Process & Index Uploaded Files", type="primary"):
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
                        f"✅ **{record['doc_name']}** indexed ({pages_info}, {record['chunk_count']} chunks)."
                    )
                    success_count += 1
                except DocumentLoadError as exc:
                    st.error(f"❌ **{uploaded.name}**: {exc}")
                except Exception as exc:
                    st.error(f"❌ Unexpected error processing **{uploaded.name}**: {exc}")

            progress_bar.progress(1.0)
            status_text.text(f"Finished: {success_count}/{len(uploaded_files)} file(s) indexed.")
            st.session_state["last_status"] = (
                f"Indexed {success_count}/{len(uploaded_files)} uploaded file(s)."
            )
