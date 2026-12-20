import html
import streamlit as st

from core.document_processor import DocumentProcessor


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes or 0)
    return f"{size / (1024 * 1024):.1f} MB" if size >= 1024 * 1024 else f"{size / 1024:.0f} KB"


def render_document_library(processor: DocumentProcessor) -> None:
    """Render the document vault with clean, warm document cards."""
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">YOUR KNOWLEDGE BASE</div>
          <h1>Document vault</h1>
          <p>Manage your files, check indexing status, and keep your searchable knowledge base organized.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    docs = processor.list_documents()
    indexed = sum(1 for d in docs if str(d.get("status", "")).lower() == "indexed")
    a, b, c = st.columns(3)
    a.metric("All documents", len(docs))
    b.metric("Indexed", indexed)
    c.metric("Total chunks", sum(int(d.get("chunk_count", 0) or 0) for d in docs))

    top_left, top_right = st.columns([3, 1])
    with top_left:
        search = st.text_input("Search documents", placeholder="Find a file by name…", label_visibility="collapsed")
    with top_right:
        if st.button("↻ Rebuild index", use_container_width=True, disabled=not docs):
            with st.spinner("Rebuilding semantic and keyword indexes…"):
                total = processor.rebuild_index(
                    chunk_size=st.session_state.get("chunk_size", 800),
                    chunk_overlap=st.session_state.get("chunk_overlap", 150),
                )
            st.success(f"Index rebuilt successfully with {total} chunks.")
            st.rerun()

    filtered = [d for d in docs if search.lower() in str(d.get("doc_name", "")).lower()]
    if not filtered:
        st.info("No documents match your search." if docs else "Your vault is empty. Upload a PDF or Word document to get started.")
        if not docs and st.button("＋ Upload documents", type="primary"):
            st.session_state["current_page"] = "Upload Documents"
            st.rerun()
        return

    for doc in filtered:
        safe_name = html.escape(str(doc.get("doc_name", "Untitled document")))
        pages = doc.get("total_pages")
        page_label = f"{pages} pages" if pages is not None else "DOCX document"
        with st.container(border=True):
            left, middle, right = st.columns([4, 2.2, 1.1])
            with left:
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:12px"><div class="dm-icon-tile">📄</div><div><div class="dm-doc-title">{safe_name}</div><div class="dm-muted">{_format_size(doc.get("size_bytes", 0))} · {html.escape(page_label)}</div></div></div>',
                    unsafe_allow_html=True,
                )
            with middle:
                st.caption(f"{int(doc.get('chunk_count', 0) or 0)} chunks")
                if str(doc.get("status", "")).lower() == "indexed":
                    st.markdown('<span class="dm-pill">✓ Indexed and searchable</span>', unsafe_allow_html=True)
                else:
                    st.caption(html.escape(str(doc.get("status", "Added"))))
            with right:
                if st.button("Delete", key=f"delete_doc_{doc['doc_id']}", use_container_width=True):
                    processor.delete_document(doc["doc_id"])
                    st.session_state["last_status"] = f"Deleted {doc.get('doc_name', 'document')}."
                    st.rerun()
