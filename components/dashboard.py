import html
from datetime import datetime

import streamlit as st


def _open_page(page: str) -> None:
    st.session_state["current_page"] = page
    st.rerun()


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


def _doc_icon(file_type: str) -> str:
    return {"pdf": "📕", "docx": "📘"}.get(str(file_type).lower(), "📄")


def _render_document_rows(rows: list[dict]) -> None:
    if not rows:
        st.markdown(
            """
            <div style="padding:2rem 1rem;text-align:center">
              <div style="font-size:2rem;margin-bottom:.4rem">📂</div>
              <div class="dm-doc-title">No documents in this view</div>
              <div class="dm-muted">Upload a PDF or Word document to start building your knowledge base.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    h1, h2, h3, h4, h5 = st.columns([4.2, .75, 1.05, 1.0, 1.35])
    h1.caption("NAME")
    h2.caption("TYPE")
    h3.caption("SOURCE")
    h4.caption("AI USAGE")
    h5.caption("LAST UPDATED")
    st.markdown("<div class='dm-table-rule'></div>", unsafe_allow_html=True)

    for index, doc in enumerate(rows):
        name = html.escape(str(doc.get("doc_name", "Untitled document")))
        file_type = html.escape(str(doc.get("file_type", "file")).upper())
        status = str(doc.get("status", "Added")).lower()
        size = _format_size(doc.get("size_bytes", 0))
        updated = _format_date(doc.get("uploaded_at", ""))
        icon = _doc_icon(doc.get("file_type", ""))
        name_col, type_col, status_col, size_col, date_col = st.columns([4.2, .75, 1.05, 1.0, 1.35])
        with name_col:
            st.markdown(
                f"""
                <div style="display:flex;align-items:center;gap:10px;padding:.42rem 0">
                  <div class="dm-file-icon">{icon}</div>
                  <div style="min-width:0">
                    <div class="dm-doc-title">{name}</div>
                    <div class="dm-muted">{int(doc.get('chunk_count', 0) or 0)} searchable chunks</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with type_col:
            st.markdown(f"<div style='padding-top:.72rem'><span class='dm-type-pill'>{file_type}</span></div>", unsafe_allow_html=True)
        with status_col:
            if status == "indexed":
                st.markdown("<div style='padding-top:.72rem'><span class='dm-status-good'>● Indexed</span></div>", unsafe_allow_html=True)
            else:
                st.markdown("<div style='padding-top:.72rem'><span class='dm-status-pending'>● Review</span></div>", unsafe_allow_html=True)
        with size_col:
            st.markdown(f"<div class='dm-table-cell'>{size}</div>", unsafe_allow_html=True)
        with date_col:
            st.markdown(f"<div class='dm-table-cell'>{updated}</div>", unsafe_allow_html=True)
        if index < len(rows) - 1:
            st.markdown("<div class='dm-table-rule'></div>", unsafe_allow_html=True)


def render_dashboard(documents: list, total_chunks: int, total_questions: int, last_status: str) -> None:
    """Render DocuMind's enterprise-style knowledge base overview using real workspace data."""
    indexed = [doc for doc in documents if str(doc.get("status", "")).lower() == "indexed"]
    needs_review = [doc for doc in documents if str(doc.get("status", "")).lower() != "indexed"]
    total_size = sum(int(doc.get("size_bytes", 0) or 0) for doc in documents)
    file_sources = len({str(doc.get("file_type", "")).lower() for doc in documents if doc.get("file_type")})
    health = round((len(indexed) / len(documents)) * 100) if documents else 0

    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">DOCUMIND KNOWLEDGE WORKSPACE</div>
          <h1>Knowledge Base <span style="font-size:1rem;color:#9AA7BB;font-weight:500">ⓘ</span></h1>
          <p>Organize, manage, and make your documents accessible to your AI assistant.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metrics_col, health_col = st.columns([4.35, 1.2], gap="medium")
    with metrics_col:
        k1, k2, k3, k4 = st.columns(4, gap="small")
        k1.metric("▤  Total Documents", f"{len(documents):,}", "Your knowledge base")
        k2.metric("▥  Total Size", _format_size(total_size), "Storage used")
        k3.metric("◉  Sources", f"{file_sources:,}", "PDF and Word files")
        k4.metric("✦  AI Usage", f"{int(total_questions):,}", "Questions this session")
    with health_col:
        with st.container(border=True):
            st.markdown('<div class="dm-section-title">Knowledge Health</div>', unsafe_allow_html=True)
            st.markdown(
                f"""
                <div class="dm-health-ring-wrap">
                  <div class="dm-health-ring" style="--health:{health * 3.6}deg">
                    <div><strong>{health}%</strong><span>Healthy</span></div>
                  </div>
                  <div class="dm-health-legend">
                    <div><i class="dm-dot-green"></i><span>Indexed</span><b>{len(indexed)}</b></div>
                    <div><i class="dm-dot-amber"></i><span>Needs review</span><b>{len(needs_review)}</b></div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption(f"{len(indexed)} of {len(documents)} documents are ready for retrieval.")

    content_col, right_col = st.columns([3.45, 1.18], gap="medium")
    with content_col:
        with st.container(border=True):
            st.markdown(
                """
                <div style="display:flex;align-items:center;justify-content:space-between;gap:10px">
                  <div class="dm-section-title" style="margin:0">All content</div>
                  <span class="dm-muted">Your searchable document library</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            tab_all, tab_indexed, tab_review = st.tabs(["All content", "Indexed", "Needs review"])
            search = str(st.session_state.get("global_search", "")).strip().lower()

            def _filter(items: list[dict]) -> list[dict]:
                if not search:
                    return items
                return [
                    item for item in items
                    if search in str(item.get("doc_name", "")).lower()
                    or search in str(item.get("file_type", "")).lower()
                ]

            all_sorted = sorted(documents, key=lambda item: str(item.get("uploaded_at", "")), reverse=True)
            with tab_all:
                st.markdown(
                    f"<div class='dm-muted' style='margin:.55rem 0 .45rem'>Showing {len(_filter(all_sorted))} document(s)</div>",
                    unsafe_allow_html=True,
                )
                _render_document_rows(_filter(all_sorted)[:9])
            with tab_indexed:
                selected = _filter(sorted(indexed, key=lambda item: str(item.get("uploaded_at", "")), reverse=True))
                st.markdown(f"<div class='dm-muted' style='margin:.55rem 0 .45rem'>Showing {len(selected)} indexed document(s)</div>", unsafe_allow_html=True)
                _render_document_rows(selected[:9])
            with tab_review:
                selected = _filter(sorted(needs_review, key=lambda item: str(item.get("uploaded_at", "")), reverse=True))
                st.markdown(f"<div class='dm-muted' style='margin:.55rem 0 .45rem'>Showing {len(selected)} document(s) needing attention</div>", unsafe_allow_html=True)
                _render_document_rows(selected[:9])

            if documents and st.button("Open full knowledge base  →", key="dm_open_full_library", use_container_width=True):
                _open_page("Document Library")
            if not documents and st.button("＋  Add your first document", type="primary", use_container_width=True):
                _open_page("Upload Documents")

    with right_col:
        with st.container(border=True):
            st.markdown('<div class="dm-section-title">Recently added</div>', unsafe_allow_html=True)
            recent = sorted(documents, key=lambda item: str(item.get("uploaded_at", "")), reverse=True)[:5]
            if not recent:
                st.markdown('<div class="dm-muted">New documents will appear here after upload.</div>', unsafe_allow_html=True)
            for doc in recent:
                icon = _doc_icon(doc.get("file_type", ""))
                name = html.escape(str(doc.get("doc_name", "Untitled document")))
                st.markdown(
                    f"""
                    <div class="dm-recent-item">
                      <div class="dm-file-icon">{icon}</div>
                      <div style="min-width:0">
                        <div class="dm-doc-title">{name}</div>
                        <div class="dm-muted">{_format_date(doc.get('uploaded_at', ''))}</div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.container(border=True):
            st.markdown('<div class="dm-section-title">Workspace activity</div>', unsafe_allow_html=True)
            st.markdown(
                f"""
                <div class="dm-activity-item">
                  <div class="dm-activity-dot"></div>
                  <div><div class="dm-doc-title">Latest activity</div><div class="dm-muted">{html.escape(str(last_status))}</div></div>
                </div>
                <div class="dm-activity-item">
                  <div class="dm-activity-dot dm-activity-blue"></div>
                  <div><div class="dm-doc-title">AI questions this session</div><div class="dm-muted">{int(total_questions)} questions asked</div></div>
                </div>
                <div class="dm-activity-item">
                  <div class="dm-activity-dot dm-activity-violet"></div>
                  <div><div class="dm-doc-title">Document sources</div><div class="dm-muted">{file_sources} file format(s) in your library</div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Open AI workspace  →", key="dm_dashboard_open_ai", use_container_width=True):
                _open_page("AI Chat Assistant")
