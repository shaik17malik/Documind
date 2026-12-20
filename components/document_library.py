import streamlit as st

from core.document_processor import DocumentProcessor


def render_document_library(processor: DocumentProcessor) -> None:
    """Render the document library with delete and index rebuild controls."""
    st.title("Document Library")

    docs = processor.list_documents()
    if not docs:
        st.info("No documents uploaded yet. Go to **Upload Documents** to get started.")
        return

    col_rebuild, _ = st.columns([1, 3])
    with col_rebuild:
        if st.button("🔄 Rebuild Full Index", use_container_width=True):
            with st.spinner("Rebuilding FAISS and BM25 indexes..."):
                total = processor.rebuild_index(
                    chunk_size=st.session_state.get("chunk_size", 800),
                    chunk_overlap=st.session_state.get("chunk_overlap", 150),
                )
            st.success(f"Index rebuilt with {total} total chunks.")
            st.rerun()

    st.divider()
    for doc in docs:
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([3, 1.2, 1.2, 1.2, 1])
            c1.markdown(f"**{doc['doc_name']}**")
            size_kb = doc["size_bytes"] / 1024.0
            c2.caption(f"Size: {size_kb:.1f} KB")
            pages_str = str(doc["total_pages"]) if doc["total_pages"] is not None else "N/A (DOCX)"
            c3.caption(f"Pages: {pages_str}")
            c4.caption(f"Chunks: {doc['chunk_count']} | {doc['status']}")
            if c5.button("🗑️ Delete", key=f"del_{doc['doc_id']}", use_container_width=True):
                processor.delete_document(doc["doc_id"])
                st.session_state["last_status"] = f"Deleted {doc['doc_name']}."
                st.rerun()
