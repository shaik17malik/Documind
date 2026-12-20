import html
from datetime import datetime

import streamlit as st

from core.document_processor import DocumentProcessor


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes or 0)
    if size <= 0:
        return "0 B"
    if size >= 1024 ** 3:
        return f"{size / (1024 ** 3):.1f} GB"
    if size >= 1024 ** 2:
        return f"{size / (1024 ** 2):.1f} MB"
    return f"{max(1, round(size / 1024))} KB"


def _format_date(value: str) -> str:
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%b %d, %Y")
    except (TypeError, ValueError):
        return "—"


def _render_rows(rows: list[dict], processor: DocumentProcessor, key_prefix: str) -> None:
    if not rows:
        st.markdown(
            """
            <div style="padding:2.2rem 1rem;text-align:center">
              <div style="font-size:2rem;margin-bottom:.45rem">📂</div>
              <div class="dm-doc-title">Nothing to show here</div>
              <div class="dm-muted">Try another filter or upload a document to get started.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    h_name, h_type, h_chunks, h_status, h_updated, h_action = st.columns([3.4, .75, .85, 1.05, 1.2, .75])
    h_name.caption("NAME")
    h_type.caption("TYPE")
    h_chunks.caption("CHUNKS")
    h_status.caption("STATUS")
    h_updated.caption("UPDATED")
    h_action.caption("ACTION")
    st.markdown("<div class='dm-table-rule'></div>", unsafe_allow_html=True)

    for index, doc in enumerate(rows):
        name = html.escape(str(doc.get("doc_name", "Untitled document")))
        file_type = str(doc.get("file_type", "file")).lower()
        icon = {"pdf": "📕", "docx": "📘"}.get(file_type, "📄")
        file_type_label = html.escape(file_type.upper())
        status = str(doc.get("status", "Added")).lower()
        doc_id = str(doc.get("doc_id", ""))

        c_name, c_type, c_chunks, c_status, c_updated, c_action = st.columns([3.4, .75, .85, 1.05, 1.2, .75])
        with c_name:
            st.markdown(
                f"""
                <div style="display:flex;align-items:center;gap:9px;padding:.42rem 0">
                  <div class="dm-file-icon">{icon}</div>
                  <div style="min-width:0">
                    <div class="dm-doc-title">{name}</div>
                    <div class="dm-muted">{_format_size(doc.get('size_bytes', 0))}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c_type:
            st.markdown(f"<div style='padding-top:.72rem'><span class='dm-type-pill'>{file_type_label}</span></div>", unsafe_allow_html=True)
        with c_chunks:
            st.markdown(f"<div class='dm-table-cell'>{int(doc.get('chunk_count', 0) or 0)}</div>", unsafe_allow_html=True)
        with c_status:
            if status == "indexed":
                st.markdown("<div style='padding-top:.72rem'><span class='dm-status-good'>● Indexed</span></div>", unsafe_allow_html=True)
            else:
                st.markdown("<div style='padding-top:.72rem'><span class='dm-status-pending'>● Review</span></div>", unsafe_allow_html=True)
        with c_updated:
            st.markdown(f"<div class='dm-table-cell'>{_format_date(doc.get('uploaded_at', ''))}</div>", unsafe_allow_html=True)
        with c_action:
            if st.button("Delete", key=f"delete_doc_{key_prefix}_{doc_id}", use_container_width=True):
                processor.delete_document(doc["doc_id"])
                st.session_state["last_status"] = f"Deleted {doc.get('doc_name', 'document')}."
                st.rerun()

        if index < len(rows) - 1:
            st.markdown("<div class='dm-table-rule'></div>", unsafe_allow_html=True)


def render_document_library(processor: DocumentProcessor) -> None:
    """Render the searchable, table-based DocuMind knowledge base."""
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">DOCUMENT MANAGEMENT</div>
          <h1>Knowledge Base</h1>
          <p>Manage your files, check indexing health, and keep your searchable document collection organized.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    docs = sorted(
        processor.list_documents(),
        key=lambda item: str(item.get("uploaded_at", "")),
        reverse=True,
    )
    indexed = [doc for doc in docs if str(doc.get("status", "")).lower() == "indexed"]
    review = [doc for doc in docs if str(doc.get("status", "")).lower() != "indexed"]
    total_size = sum(int(doc.get("size_bytes", 0) or 0) for doc in docs)
    total_chunks = sum(int(doc.get("chunk_count", 0) or 0) for doc in docs)

    metric_cols = st.columns(4, gap="small")
    metric_cols[0].metric("Total Documents", f"{len(docs):,}")
    metric_cols[1].metric("Storage Used", _format_size(total_size))
    metric_cols[2].metric("Indexed Chunks", f"{total_chunks:,}")
    metric_cols[3].metric("Needs Review", f"{len(review):,}")

    search_col, action_col = st.columns([4.2, 1.25], gap="small")
    with search_col:
        search = str(st.session_state.get("global_search", "")).strip().lower()
        st.markdown(
            f"<div class='dm-muted' style='padding:.65rem 0'>"
            f"{len(docs)} document(s) in your knowledge base"
            f"{' · Filter: ' + html.escape(search) if search else ''}</div>",
            unsafe_allow_html=True,
        )
    with action_col:
        if st.button("↻  Rebuild index", key="dm_rebuild_index", use_container_width=True, disabled=not docs):
            with st.spinner("Rebuilding semantic and keyword indexes…"):
                total = processor.rebuild_index(
                    chunk_size=st.session_state.get("chunk_size", 800),
                    chunk_overlap=st.session_state.get("chunk_overlap", 150),
                )
            st.success(f"Index rebuilt successfully with {total} chunks.")
            st.rerun()

    if search:
        docs = [
            doc for doc in docs
            if search in str(doc.get("doc_name", "")).lower()
            or search in str(doc.get("file_type", "")).lower()
        ]
        indexed = [doc for doc in docs if str(doc.get("status", "")).lower() == "indexed"]
        review = [doc for doc in docs if str(doc.get("status", "")).lower() != "indexed"]

    with st.container(border=True):
        tab_all, tab_indexed, tab_review = st.tabs(["All content", "Indexed", "Needs review"])
        with tab_all:
            _render_rows(docs, processor, 'all')
        with tab_indexed:
            _render_rows(indexed, processor, 'indexed')
        with tab_review:
            _render_rows(review, processor, 'review')

    if not docs:
        if st.button("＋  Add documents", key="dm_library_upload", type="primary"):
            st.session_state["current_page"] = "Upload Documents"
            st.rerun()
