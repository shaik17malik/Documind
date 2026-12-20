import html

import streamlit as st

from core.document_loader import DocumentLoadError
from core.document_processor import DocumentProcessor


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes or 0)
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    return f"{max(1, round(size / 1024))} KB"


def render_upload_section(processor: DocumentProcessor) -> None:
    """Render a clear, guided document upload and indexing experience."""
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">BUILD YOUR KNOWLEDGE BASE</div>
          <h1>Upload documents</h1>
          <p>Add your PDF and Word files. DocuMind extracts their content, creates searchable chunks,
          and prepares them for evidence-backed answers.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:13px;margin-bottom:.45rem">
              <div class="dm-icon-tile" style="margin:0">⬆</div>
              <div>
                <div class="dm-doc-title" style="font-size:1.08rem">Add files to your workspace</div>
                <div class="dm-muted">Select one or more files to build your searchable library.</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        uploaded_files = st.file_uploader(
            "Select PDF or DOCX files",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            help="PDF and DOCX files are supported. You can select multiple files at once.",
        )
        st.markdown(
            """
            <div class="dm-muted" style="margin-top:.25rem">
              <strong style="color:#405B52">Supported formats:</strong> PDF and DOCX
              <span style="padding:0 .4rem">•</span>
              <strong style="color:#405B52">Processing:</strong> Text extraction, chunking, FAISS and BM25 indexing
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div class="dm-section-title" style="margin-top:1.35rem">From file to answers</div>', unsafe_allow_html=True)
    step_cols = st.columns(3, gap="medium")
    steps = [
        ("01", "Extract", "Read text and page information from PDF and Word files."),
        ("02", "Index", "Split content into chunks and prepare semantic and keyword search."),
        ("03", "Ask", "Explore your documents through answers with source evidence."),
    ]
    for column, (number, title, description) in zip(step_cols, steps):
        with column:
            with st.container(border=True):
                st.markdown(
                    f'<div class="dm-pill">STEP {number}</div><div class="dm-doc-title" style="margin-top:.7rem">{title}</div><div class="dm-muted">{description}</div>',
                    unsafe_allow_html=True,
                )

    if uploaded_files:
        st.markdown(
            f'<div class="dm-section-title" style="margin-top:1.35rem">{len(uploaded_files)} file(s) ready to process</div>',
            unsafe_allow_html=True,
        )
        for item in uploaded_files:
            safe_name = html.escape(item.name)
            suffix = item.name.rsplit(".", 1)[-1].upper() if "." in item.name else "FILE"
            with st.container(border=True):
                file_col, size_col = st.columns([5, 1])
                with file_col:
                    st.markdown(
                        f"""
                        <div style="display:flex;align-items:center;gap:12px">
                          <div class="dm-icon-tile" style="margin:0">{'📕' if suffix == 'PDF' else '📘'}</div>
                          <div>
                            <div class="dm-doc-title">{safe_name}</div>
                            <div class="dm-muted">{suffix} document</div>
                          </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with size_col:
                    st.markdown(
                        f'<div style="text-align:right;padding-top:.45rem;color:#52675F;font-weight:700">{_format_size(item.size)}</div>',
                        unsafe_allow_html=True,
                    )

        if st.button("Process and index documents", type="primary", use_container_width=True):
            progress_bar = st.progress(0.0)
            status_text = st.empty()
            success_count = 0
            failures = []

            for idx, uploaded in enumerate(uploaded_files):
                file_bytes = uploaded.getvalue()

                def _cb(msg: str, frac: float) -> None:
                    overall = (idx + frac) / max(1, len(uploaded_files))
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
                    pages_info = (
                        f"{record['total_pages']} pages"
                        if record["total_pages"] is not None
                        else "Word document"
                    )
                    st.success(
                        f"{record['doc_name']} indexed · {pages_info} · "
                        f"{record['chunk_count']} searchable chunks"
                    )
                    success_count += 1
                except DocumentLoadError as exc:
                    failures.append(f"{uploaded.name}: {exc}")
                except Exception as exc:
                    failures.append(f"{uploaded.name}: {exc}")

            progress_bar.progress(1.0)
            if failures:
                for failure in failures:
                    st.error(failure)

            st.session_state["last_status"] = (
                f"Indexed {success_count}/{len(uploaded_files)} uploaded file(s)."
            )
            status_text.success(
                f"Completed: {success_count} of {len(uploaded_files)} file(s) indexed."
            )
            if success_count:
                st.session_state["current_page"] = "Document Library"
                st.rerun()
