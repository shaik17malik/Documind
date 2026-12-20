import html
import streamlit as st


def _open_page(page: str) -> None:
    st.session_state["current_page"] = page
    st.rerun()


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes or 0)
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    return f"{size / 1024:.0f} KB"


def render_dashboard(documents: list, total_chunks: int, total_questions: int, last_status: str) -> None:
    """Document-first overview for the DocuMind Paperless AI Workspace."""
    indexed_count = sum(1 for doc in documents if str(doc.get("status", "")).lower() == "indexed")
    pending_count = max(0, len(documents) - indexed_count)

    st.markdown(
        """
        <div class="dm-eyebrow">PAPERLESS AI WORKSPACE</div>
        <div class="dm-hero">
          <div class="dm-pill">● Your document workspace</div>
          <h1>Make your documents work for you.</h1>
          <div class="dm-subtitle">Bring your PDFs and Word files together. Ask questions in plain language and inspect the evidence behind every answer.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total documents", len(documents), help="PDF and Word documents in your library")
    c2.metric("Successfully indexed", indexed_count, help="Documents ready for retrieval")
    c3.metric("Knowledge chunks", total_chunks, help="Text segments available to search")
    c4.metric("Questions asked", total_questions, help="Questions asked in this session")

    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown('<div class="dm-section-title">Recent documents</div>', unsafe_allow_html=True)
        if not documents:
            with st.container(border=True):
                st.markdown('<div style="text-align:center;padding:1.3rem .5rem"><div style="font-size:2.2rem">📂</div><div class="dm-doc-title">Your document space is ready</div><div class="dm-muted">Upload a PDF or Word file to start building your searchable knowledge base.</div></div>', unsafe_allow_html=True)
                if st.button("＋ Upload your first document", type="primary", use_container_width=True):
                    _open_page("Upload Documents")
        else:
            for doc in list(reversed(documents))[:5]:
                doc_name = html.escape(str(doc.get("doc_name", "Untitled document")))
                pages = doc.get("total_pages")
                page_label = f"{pages} pages" if pages is not None else "Word document"
                status = str(doc.get("status", "Added"))
                with st.container(border=True):
                    a, b = st.columns([5, 1.25])
                    with a:
                        st.markdown(
                            f'<div style="display:flex;gap:12px;align-items:center"><div class="dm-icon-tile">📄</div><div><div class="dm-doc-title">{doc_name}</div><div class="dm-muted">{_format_size(doc.get("size_bytes", 0))} · {html.escape(page_label)} · {int(doc.get("chunk_count", 0) or 0)} chunks</div></div></div>',
                            unsafe_allow_html=True,
                        )
                    with b:
                        if status.lower() == "indexed":
                            st.markdown('<span class="dm-pill">✓ Indexed</span>', unsafe_allow_html=True)
                        else:
                            st.caption(status)
            if st.button("View all documents →", use_container_width=True):
                _open_page("Document Library")

    with right:
        st.markdown('<div class="dm-section-title">Quick actions</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="dm-icon-tile">⬆</div><div class="dm-doc-title">Add documents</div><div class="dm-muted">Upload PDFs and Word files to your workspace.</div>', unsafe_allow_html=True)
            if st.button("Upload documents", type="primary", use_container_width=True):
                _open_page("Upload Documents")
            st.markdown('<div style="height:8px"></div><div class="dm-icon-tile">✦</div><div class="dm-doc-title">Ask DocuMind</div><div class="dm-muted">Search your files with evidence-backed AI answers.</div>', unsafe_allow_html=True)
            if st.button("Open AI workspace", use_container_width=True):
                _open_page("AI Chat Assistant")
            st.markdown('<div style="height:8px"></div><div class="dm-icon-tile">▤</div><div class="dm-doc-title">Browse document vault</div><div class="dm-muted">Review files and manage your indexed library.</div>', unsafe_allow_html=True)
            if st.button("Open document vault", use_container_width=True):
                _open_page("Document Library")

        st.markdown('<div class="dm-section-title">Indexing overview</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex;justify-content:space-between"><span class="dm-muted">Indexed documents</span><b style="color:#183532">{indexed_count} / {len(documents)}</b></div>',
                unsafe_allow_html=True,
            )
            st.progress(indexed_count / len(documents) if documents else 0.0)
            x, y = st.columns(2)
            x.metric("Ready", indexed_count)
            y.metric("Needs attention", pending_count)
            st.caption(f"Latest activity: {last_status}")

    st.markdown('<div class="dm-section-title">How DocuMind works</div>', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    for col, icon, title, description in [
        (s1, "①", "Upload", "Add PDF and DOCX files. DocuMind extracts text and page information."),
        (s2, "②", "Index", "Text is split into chunks and indexed using semantic and keyword retrieval."),
        (s3, "③", "Ask and verify", "Ask questions and inspect the cited source passages behind each answer."),
    ]:
        with col:
            with st.container(border=True):
                st.markdown(f'<div class="dm-icon-tile">{icon}</div><div class="dm-doc-title">{title}</div><div class="dm-muted">{description}</div>', unsafe_allow_html=True)
