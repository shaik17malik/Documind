import html
from datetime import datetime
import streamlit as st

from components.dashboard import show_delete_confirmation_dialog, show_document_details_dialog
from components.styles import file_badge_html, navigate_to, status_pill_html, type_pill_html
from core.document_processor import DocumentProcessor


def _format_date(iso_str: str) -> str:
    if not iso_str:
        return "Recently"
    try:
        return datetime.fromisoformat(iso_str).strftime("%b %d, %Y")
    except ValueError:
        return iso_str[:10]


def render_document_library(processor: DocumentProcessor, search_query: str = "") -> None:
    """Render Document Vault with search, filters, details modal, AI Workspace launch, delete confirmation, and index rebuild."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">Document Vault</h1>'
        '<p class="dm-page-sub">Inspect indexed documents, rebuild FAISS &amp; BM25 indexes, or manage stored files.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    docs = processor.list_documents()
    if not docs:
        with st.container(border=True):
            st.info("No documents uploaded yet. Upload PDF or Word files to populate your Document Vault.")
            if st.button("Upload Documents", icon=":material/upload:", type="primary", key="vault_empty_upload"):
                navigate_to("Upload Documents")
                st.rerun()
        return

    with st.container(border=True):
        c_search, c_type, c_sort, c_rebuild = st.columns([2.0, 0.9, 1.1, 1.2], gap="small")
        with c_search:
            q = st.text_input(
                "Filter vault",
                value=search_query,
                placeholder="Filter documents by filename...",
                label_visibility="collapsed",
                key="lib_filter_input",
            ).strip().lower()
        with c_type:
            ft_filter = st.selectbox(
                "Type",
                ["All Types", "PDF", "DOCX"],
                label_visibility="collapsed",
                key="lib_type_filter",
            )
        with c_sort:
            sort_by = st.selectbox(
                "Sort",
                ["Recently Updated", "Name (A-Z)", "Most Chunks", "Largest Size"],
                label_visibility="collapsed",
                key="lib_sort_by",
            )
        with c_rebuild:
            if st.button("Rebuild Index", icon=":material/refresh:", use_container_width=True, key="lib_rebuild_btn"):
                with st.spinner("Rebuilding FAISS and BM25 indexes..."):
                    total = processor.rebuild_index(
                        chunk_size=st.session_state.get("chunk_size", 800),
                        chunk_overlap=st.session_state.get("chunk_overlap", 150),
                    )
                st.success(f"Index rebuilt cleanly with {total} total chunks.")
                st.rerun()

    filtered = list(docs)
    if ft_filter != "All Types":
        filtered = [d for d in filtered if (d.get("file_type") or "").upper() == ft_filter]
    if q:
        filtered = [d for d in filtered if q in (d.get("doc_name") or "").lower()]

    if sort_by == "Most Chunks":
        filtered.sort(key=lambda d: d.get("chunk_count", 0), reverse=True)
    elif sort_by == "Largest Size":
        filtered.sort(key=lambda d: d.get("size_bytes", 0), reverse=True)
    elif sort_by == "Name (A-Z)":
        filtered.sort(key=lambda d: (d.get("doc_name") or "").lower())
    else:
        filtered.sort(key=lambda d: d.get("uploaded_at", ""), reverse=True)

    if not filtered:
        with st.container(border=True):
            st.info("No documents match your current search or filter criteria.")
        return

    st.markdown("<div style='height:0.25rem;'></div>", unsafe_allow_html=True)
    for doc in filtered:
        doc_id = doc["doc_id"]
        doc_name = doc["doc_name"]
        ft = doc.get("file_type", "pdf")
        size_kb = doc["size_bytes"] / 1024.0
        pages_str = f"{doc['total_pages']} page(s)" if doc.get("total_pages") is not None else "Word Doc"
        date_str = _format_date(doc.get("uploaded_at", ""))

        with st.container(border=True):
            c1, c2, c3, c4, c5, c6 = st.columns([2.8, 0.75, 1.1, 1.0, 0.9, 0.9], gap="small")
            c1.markdown(
                f"<div class='dm-file-row'>{file_badge_html(ft)}"
                f"<div style='min-width:0;'>"
                f"<div style='font-weight:700;color:#0F172A;font-size:0.88rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>{html.escape(doc_name)}</div>"
                f"<div style='font-size:0.74rem;color:#64748B;'>ID: {html.escape(doc_id)} · {date_str}</div>"
                f"</div></div>",
                unsafe_allow_html=True,
            )
            c2.markdown(f"<div style='padding-top:0.35rem;'>{type_pill_html(ft)}</div>", unsafe_allow_html=True)
            c3.markdown(
                f"<div style='font-size:0.8rem;color:#0F172A;font-weight:600;'>{doc['chunk_count']} chunks</div>"
                f"<div style='font-size:0.74rem;color:#64748B;'>{pages_str} · {size_kb:.1f} KB</div>",
                unsafe_allow_html=True,
            )
            c4.markdown(f"<div style='padding-top:0.35rem;'>{status_pill_html(doc.get('status', 'Indexed'))}</div>", unsafe_allow_html=True)
            if c5.button("Details", icon=":material/visibility:", key=f"vault_det_{doc_id}", use_container_width=True):
                show_document_details_dialog(doc, processor)
            if c6.button("Delete", icon=":material/delete:", key=f"vault_del_{doc_id}", use_container_width=True):
                show_delete_confirmation_dialog(doc, processor)
