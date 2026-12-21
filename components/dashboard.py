import html
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List, Optional

import streamlit as st

from components.icons import lucide_svg
from components.styles import (
    file_badge_html,
    mini_bars_svg,
    navigate_to,
    render_health_donut_html,
    render_kpi_card_html,
    status_pill_html,
    type_pill_html,
)
from core.document_processor import DocumentProcessor


def _format_size(total_bytes: int) -> str:
    if total_bytes >= 1024 * 1024 * 1024:
        return f"{total_bytes / (1024 ** 3):.2f} GB"
    if total_bytes >= 1024 * 1024:
        return f"{total_bytes / (1024 ** 2):.2f} MB"
    return f"{total_bytes / 1024:.1f} KB"


def _format_date(iso_str: str) -> str:
    if not iso_str:
        return "Recently"
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%b %d, %Y")
    except ValueError:
        return iso_str[:10]


def _format_time(iso_str: str) -> str:
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%b %d, %H:%M")
    except ValueError:
        return iso_str[:16]


def _compute_daily_upload_series(documents: List[Dict[str, Any]]) -> Optional[List[int]]:
    """Build a real cumulative upload series only when >= 2 distinct dates exist."""
    dates = []
    for d in documents:
        iso = d.get("uploaded_at", "")
        if iso:
            dates.append(iso[:10])
    counts = Counter(dates)
    if len(counts) < 2:
        return None
    running = 0
    series = []
    for day in sorted(counts.keys())[-7:]:
        running += counts[day]
        series.append(running)
    return series


@st.dialog("Document Details")
def show_document_details_dialog(doc: Dict[str, Any], processor: DocumentProcessor) -> None:
    """Display full metadata, processing status, and extracted chunk previews for a document."""
    doc_name = doc.get("doc_name", "Untitled")
    ft = (doc.get("file_type") or "pdf").upper()
    pages = doc.get("total_pages")
    pages_str = f"{pages} page(s)" if pages is not None else "N/A (Word Document)"
    size_str = _format_size(doc.get("size_bytes", 0))

    st.markdown(f"### {doc_name}")
    st.markdown(
        f"""
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0.65rem;margin:0.65rem 0 0.9rem 0;">
  <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:0.7rem 0.85rem;">
    <div style="font-size:0.74rem;font-weight:600;color:#64748B;">File Type</div>
    <div style="font-size:1.15rem;font-weight:700;color:#0F172A;margin-top:0.15rem;">{html.escape(ft)}</div>
  </div>
  <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:0.7rem 0.85rem;">
    <div style="font-size:0.74rem;font-weight:600;color:#64748B;">Status</div>
    <div style="font-size:1.15rem;font-weight:700;color:#0F172A;margin-top:0.15rem;">{html.escape(doc.get("status", "Indexed"))}</div>
  </div>
  <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:0.7rem 0.85rem;">
    <div style="font-size:0.74rem;font-weight:600;color:#64748B;">Chunks</div>
    <div style="font-size:1.15rem;font-weight:700;color:#0F172A;margin-top:0.15rem;">{doc.get("chunk_count", 0)}</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"- **Document ID:** `{doc.get('doc_id', '')}`\n"
        f"- **Pages:** {pages_str}\n"
        f"- **File Size:** {size_str}\n"
        f"- **Uploaded:** {_format_date(doc.get('uploaded_at', ''))}\n"
        f"- **SHA-256 Hash:** `{str(doc.get('content_hash', ''))[:24]}...`"
    )

    chunks = processor.get_document_chunks(doc.get("doc_id", ""), limit=3)
    if chunks:
        st.markdown("**Extracted Chunk Preview**")
        for ch in chunks:
            pg = f"Page {ch['page_number']}" if ch.get("page_number") is not None else "Word Doc"
            with st.expander(f"Chunk #{ch.get('chunk_index', 0) + 1} · {pg}"):
                st.write(ch.get("text", ""))

    col_ask, col_close = st.columns(2)
    with col_ask:
        if st.button("Open in AI Workspace", type="primary", use_container_width=True, key=f"dlg_ask_{doc.get('doc_id')}"):
            processor.record_document_access([doc_name])
            st.session_state["chat_doc_filter"] = [doc_name]
            navigate_to("AI Workspace")
            st.rerun()
    with col_close:
        if st.button("Close", use_container_width=True, key=f"dlg_close_{doc.get('doc_id')}"):
            st.rerun()


@st.dialog("Confirm Document Deletion")
def show_delete_confirmation_dialog(doc: Dict[str, Any], processor: DocumentProcessor) -> None:
    """Confirm permanent deletion of a document from storage, FAISS, and BM25."""
    doc_name = doc.get("doc_name", "Untitled")
    doc_id = doc.get("doc_id", "")
    st.warning(
        f"Are you sure you want to delete **{doc_name}**? "
        "This will remove the uploaded file and rebuild the FAISS and BM25 indexes."
    )
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Cancel", use_container_width=True, key=f"cancel_del_{doc_id}"):
            st.rerun()
    with c2:
        if st.button("Delete Document", type="primary", use_container_width=True, key=f"confirm_del_{doc_id}"):
            processor.delete_document(doc_id)
            st.session_state["last_status"] = f"Deleted {doc_name}."
            st.rerun()


def _render_document_table(
    documents: List[Dict[str, Any]],
    processor: DocumentProcessor,
    search_query: str = "",
) -> None:
    """Render the tabbed Knowledge Base management table with real filters and row actions."""
    with st.container(border=True):
        tab_all, tab_sources = st.tabs(["All Documents", "Data Sources"])

        with tab_all:
            st.markdown('<span class="dm-table-section" style="display:none;"></span>', unsafe_allow_html=True)
            f_search, f_type, f_status, f_sort = st.columns([1.65, 0.9, 1.0, 1.25], gap="small")
            with f_search:
                st.markdown('<span class="dm-filterbar-marker" style="display:none;"></span>', unsafe_allow_html=True)
                local_filter = st.text_input(
                    "Filter documents",
                    value=search_query,
                    placeholder="Filter by document name...",
                    label_visibility="collapsed",
                    key="dash_table_filter",
                )
            with f_type:
                type_filter = st.selectbox(
                    "File Type",
                    ["All Types", "PDF", "DOCX"],
                    label_visibility="collapsed",
                    key="dash_type_filter",
                )
            with f_status:
                status_filter = st.selectbox(
                    "Status",
                    ["All Statuses", "Indexed", "Pending", "Failed"],
                    label_visibility="collapsed",
                    key="dash_status_filter",
                )
            with f_sort:
                sort_by = st.selectbox(
                    "Sort by",
                    ["Recently Updated", "Name (A-Z)", "Most Chunks", "Largest Size"],
                    label_visibility="collapsed",
                    key="dash_table_sort",
                )

            items = list(documents)
            if type_filter != "All Types":
                items = [d for d in items if (d.get("file_type") or "").upper() == type_filter]
            if status_filter != "All Statuses":
                items = [d for d in items if (d.get("status") or "Indexed").lower() == status_filter.lower()]
            q = (local_filter or "").strip().lower()
            if q:
                items = [d for d in items if q in (d.get("doc_name") or "").lower()]

            if sort_by == "Most Chunks":
                items.sort(key=lambda d: d.get("chunk_count", 0), reverse=True)
            elif sort_by == "Largest Size":
                items.sort(key=lambda d: d.get("size_bytes", 0), reverse=True)
            elif sort_by == "Name (A-Z)":
                items.sort(key=lambda d: (d.get("doc_name") or "").lower())
            else:
                items.sort(key=lambda d: d.get("uploaded_at", ""), reverse=True)

            if not items:
                st.markdown(
                    '<div style="padding:2.2rem 1rem;text-align:center;color:#64748B;">'
                    '<div style="font-size:0.98rem;font-weight:700;color:#0F172A;margin-bottom:0.3rem;">No matching documents</div>'
                    '<div style="font-size:0.84rem;">Upload PDF or Word documents using <strong>+ Add Document</strong> to populate your knowledge base.</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )
            else:
                page_size = 8
                total_items = len(items)
                total_pages_ui = max(1, (total_items + page_size - 1) // page_size)
                cur_page = min(st.session_state.get("dash_table_page", 1), total_pages_ui)
                start_idx = (cur_page - 1) * page_size
                page_items = items[start_idx : start_idx + page_size]

                st.markdown(
                    '<div class="dm-table-header">'
                    '<span>Document Name</span><span>File Type</span><span>Status</span>'
                    '<span>Knowledge Chunks</span><span>Last Updated</span><span style="text-align:right;">Actions</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                max_chunks = max((d.get("chunk_count", 1) for d in page_items), default=1) or 1
                for doc in page_items:
                    doc_id = doc.get("doc_id", "")
                    doc_name = doc.get("doc_name", "Untitled")
                    ft = (doc.get("file_type") or "pdf").lower()
                    pages = doc.get("total_pages")
                    pages_sub = f"{pages} page(s)" if pages is not None else "Word Document"
                    size_str = _format_size(doc.get("size_bytes", 0))
                    chunks = doc.get("chunk_count", 0)
                    status = doc.get("status", "Indexed")
                    date_str = _format_date(doc.get("uploaded_at", ""))
                    bars = mini_bars_svg(chunks / max_chunks)

                    c_name, c_type, c_status, c_chunks, c_date, c_act = st.columns(
                        [2.5, 0.7, 0.95, 1.1, 1.05, 0.95], gap="small"
                    )
                    with c_name:
                        st.markdown(
                            f"<div class='dm-file-row' style='padding:0.35rem 0;'>{file_badge_html(ft)}"
                            f"<div style='min-width:0;'>"
                            f"<div style='font-size:0.84rem;font-weight:600;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>{html.escape(doc_name)}</div>"
                            f"<div style='font-size:0.73rem;color:#64748B;'>{html.escape(pages_sub)} · {size_str}</div>"
                            f"</div></div>",
                            unsafe_allow_html=True,
                        )
                    with c_type:
                        st.markdown(f"<div style='padding-top:0.45rem;'>{type_pill_html(ft)}</div>", unsafe_allow_html=True)
                    with c_status:
                        st.markdown(f"<div style='padding-top:0.45rem;'>{status_pill_html(status)}</div>", unsafe_allow_html=True)
                    with c_chunks:
                        st.markdown(
                            f"<div style='display:flex;align-items:center;gap:0.45rem;padding-top:0.45rem;'>"
                            f"<span style='font-size:0.83rem;font-weight:700;color:#0F172A;min-width:22px;'>{chunks}</span>{bars}</div>",
                            unsafe_allow_html=True,
                        )
                    with c_date:
                        st.markdown(
                            f"<div style='padding-top:0.25rem;font-size:0.81rem;font-weight:500;color:#0F172A;'>{date_str}</div>"
                            f"<div style='font-size:0.71rem;color:#64748B;'>ID: {html.escape(doc_id[:8])}</div>",
                            unsafe_allow_html=True,
                        )
                    with c_act:
                        with st.popover("Actions", use_container_width=True):
                            if st.button("View Details", icon=":material/visibility:", use_container_width=True, key=f"dash_view_{doc_id}"):
                                show_document_details_dialog(doc, processor)
                            if st.button("Open in AI Workspace", icon=":material/auto_awesome:", use_container_width=True, key=f"dash_ai_{doc_id}"):
                                processor.record_document_access([doc_name])
                                st.session_state["chat_doc_filter"] = [doc_name]
                                navigate_to("AI Workspace")
                                st.rerun()
                            if st.button("Delete", icon=":material/delete:", use_container_width=True, key=f"dash_del_{doc_id}"):
                                show_delete_confirmation_dialog(doc, processor)

                    st.markdown("<hr style='margin:0.1rem 0;border:none;border-top:1px solid #F1F5F9;'/>", unsafe_allow_html=True)

                foot_l, foot_r = st.columns([2.5, 1.2])
                with foot_l:
                    st.caption(f"Showing {start_idx + 1} to {start_idx + len(page_items)} of {total_items} document(s)")
                with foot_r:
                    if total_pages_ui > 1:
                        p_prev, p_info, p_next = st.columns([1, 1, 1])
                        with p_prev:
                            if st.button("Prev", disabled=(cur_page <= 1), use_container_width=True, key="dash_prev_pg"):
                                st.session_state["dash_table_page"] = cur_page - 1
                                st.rerun()
                        with p_info:
                            st.caption(f"{cur_page} / {total_pages_ui}")
                        with p_next:
                            if st.button("Next", disabled=(cur_page >= total_pages_ui), use_container_width=True, key="dash_next_pg"):
                                st.session_state["dash_table_page"] = cur_page + 1
                                st.rerun()

        with tab_sources:
            pdf_docs = [d for d in documents if (d.get("file_type") or "").lower() == "pdf"]
            docx_docs = [d for d in documents if (d.get("file_type") or "").lower() == "docx"]
            s1, s2 = st.columns(2, gap="medium")
            with s1:
                pdf_chunks = sum(d.get("chunk_count", 0) for d in pdf_docs)
                pdf_size = _format_size(sum(d.get("size_bytes", 0) for d in pdf_docs))
                st.markdown(
                    '<div class="dm-card" style="box-shadow:none;">'
                    '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.5rem;">'
                    '<span style="font-weight:700;color:#0F172A;">PDF Documents (PyMuPDF)</span>'
                    f'{type_pill_html("PDF")}</div>'
                    f'<div style="font-size:1.35rem;font-weight:700;color:#0F172A;">{len(pdf_docs)} file(s)</div>'
                    f'<div style="font-size:0.8rem;color:#64748B;margin-top:0.25rem;">{pdf_chunks} chunks · {pdf_size}</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )
            with s2:
                docx_chunks = sum(d.get("chunk_count", 0) for d in docx_docs)
                docx_size = _format_size(sum(d.get("size_bytes", 0) for d in docx_docs))
                st.markdown(
                    '<div class="dm-card" style="box-shadow:none;">'
                    '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.5rem;">'
                    '<span style="font-weight:700;color:#0F172A;">Word Documents (python-docx)</span>'
                    f'{type_pill_html("DOCX")}</div>'
                    f'<div style="font-size:1.35rem;font-weight:700;color:#0F172A;">{len(docx_docs)} file(s)</div>'
                    f'<div style="font-size:0.8rem;color:#64748B;margin-top:0.25rem;">{docx_chunks} chunks · {docx_size}</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )


def render_dashboard(
    documents: List[Dict[str, Any]],
    processor: DocumentProcessor,
    total_chunks: int,
    total_questions: int,
    activity_events: List[Dict[str, Any]],
    search_query: str = "",
) -> None:
    """Render the Nexora-aligned Knowledge Base dashboard using live DocuMind data."""
    info_icon = lucide_svg("info", size=15, color="#94A3B8")
    st.markdown(
        f'<div style="margin-bottom:1rem;">'
        f'<h1 class="dm-page-title">Knowledge Base {info_icon}</h1>'
        f'<p class="dm-page-sub">Organize, manage and access your documents using AI-powered intelligence.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

    total_docs = len(documents)
    indexed_docs = sum(1 for d in documents if (d.get("status") or "Indexed").lower() == "indexed")
    pending_docs = sum(1 for d in documents if (d.get("status") or "").lower() == "pending")
    failed_docs = sum(1 for d in documents if (d.get("status") or "").lower() == "failed")
    pdf_count = sum(1 for d in documents if (d.get("file_type") or "").lower() == "pdf")
    docx_count = sum(1 for d in documents if (d.get("file_type") or "").lower() == "docx")
    total_bytes = sum(d.get("size_bytes", 0) for d in documents)
    healthy_pct = round((indexed_docs / total_docs) * 100) if total_docs else 0

    upload_series = _compute_daily_upload_series(documents)

    # Top Row: 4 Equal Metric Cards + Knowledge Health Donut
    col_kpis, col_health = st.columns([3.1, 1.15], gap="medium")

    with col_kpis:
        k1 = render_kpi_card_html(
            label="Total Documents",
            value=f"{total_docs:,}",
            sub_text=f"{pdf_count} PDF · {docx_count} DOCX" if total_docs else "No documents uploaded",
            icon_name="file-text",
            tone="blue",
            trend_series=upload_series,
        )
        k2 = render_kpi_card_html(
            label="Successfully Indexed",
            value=f"{indexed_docs:,}",
            sub_text=f"{healthy_pct}% ready for RAG" if total_docs else "Awaiting uploads",
            icon_name="check-circle",
            tone="purple",
            trend_series=upload_series,
        )
        k3 = render_kpi_card_html(
            label="Knowledge Chunks",
            value=f"{total_chunks:,}",
            sub_text=f"{_format_size(total_bytes)} stored" if total_docs else "FAISS + BM25 ready",
            icon_name="layers",
            tone="green",
        )
        last_gen = st.session_state.get("last_generation_ms")
        q_sub = f"Last response: {last_gen / 1000:.2f}s" if last_gen is not None else "Grounded RAG queries"
        k4 = render_kpi_card_html(
            label="Questions Asked",
            value=f"{total_questions:,}",
            sub_text=q_sub,
            icon_name="message-square",
            tone="amber",
        )
        st.markdown(f'<div class="dm-kpi-grid">{k1}{k2}{k3}{k4}</div>', unsafe_allow_html=True)

    with col_health:
        health_html = render_health_donut_html(
            indexed_count=indexed_docs,
            pending_count=pending_docs,
            failed_count=failed_docs,
        )
        st.markdown(health_html, unsafe_allow_html=True)

    st.markdown("<div style='height:0.85rem;'></div>", unsafe_allow_html=True)

    # Bottom Row: Document Management Table + Right Rail (Top Accessed & Recent Activity)
    col_main, col_rail = st.columns([3.1, 1.15], gap="medium")

    with col_main:
        _render_document_table(documents, processor, search_query=search_query)

    with col_rail:
        # Top Accessed / Recent Documents panel
        with st.container(border=True):
            top_h_l, top_h_r = st.columns([1.8, 1])
            with top_h_l:
                st.markdown('<div style="font-size:0.93rem;font-weight:700;color:#0F172A;padding-top:0.2rem;">Top Accessed</div>', unsafe_allow_html=True)
            with top_h_r:
                if st.button("View All", type="tertiary", use_container_width=True, key="rail_view_all_docs"):
                    navigate_to("Document Vault")
                    st.rerun()

            top_docs = sorted(
                documents,
                key=lambda d: (int(d.get("access_count", 0)), d.get("uploaded_at", "")),
                reverse=True,
            )[:5]

            if top_docs:
                items_html = []
                for d in top_docs:
                    acc = int(d.get("access_count", 0))
                    chunks = d.get("chunk_count", 0)
                    usage_txt = f"{acc} queries · {chunks} chunks" if acc > 0 else f"{chunks} chunks · {_format_date(d.get('uploaded_at', ''))}"
                    items_html.append(
                        f'<div class="dm-rail-item">'
                        f'<div class="dm-file-row">{file_badge_html(d.get("file_type", "pdf"))}'
                        f'<div style="min-width:0;">'
                        f'<div style="font-size:0.81rem;font-weight:600;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:175px;">{html.escape(d.get("doc_name", ""))}</div>'
                        f'<div style="font-size:0.72rem;color:#64748B;">{html.escape(usage_txt)}</div>'
                        f'</div></div></div>'
                    )
                st.markdown("".join(items_html), unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div style="font-size:0.8rem;color:#64748B;padding:0.5rem 0;">No documents uploaded yet.</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("<div style='height:0.7rem;'></div>", unsafe_allow_html=True)

        # Recent Activity panel (real events only)
        with st.container(border=True):
            act_h_l, act_h_r = st.columns([1.8, 1])
            with act_h_l:
                st.markdown('<div style="font-size:0.93rem;font-weight:700;color:#0F172A;padding-top:0.2rem;">Recent Activity</div>', unsafe_allow_html=True)
            with act_h_r:
                if st.button("View All", type="tertiary", use_container_width=True, key="rail_view_all_act"):
                    navigate_to("Analytics")
                    st.rerun()

            if activity_events:
                act_rows = []
                for ev in activity_events[:5]:
                    etype = ev.get("event_type", "indexed")
                    if etype == "error":
                        badge = '<span class="dm-file-icon" style="background:#FEE2E2;color:#DC2626;">ERR</span>'
                    elif etype == "deleted":
                        badge = '<span class="dm-file-icon" style="background:#FEF3C7;color:#B45309;">DEL</span>'
                    elif etype == "question":
                        badge = '<span class="dm-file-icon" style="background:#EFF6FF;color:#2563EB;">RAG</span>'
                    else:
                        badge = file_badge_html(ev.get("file_type") or "pdf")

                    title_txt = html.escape(ev.get("title", "Activity"))
                    detail_txt = html.escape(ev.get("detail", ""))
                    time_txt = html.escape(_format_time(ev.get("timestamp", "")))
                    sub_line = f"{detail_txt} · {time_txt}" if detail_txt and time_txt else (detail_txt or time_txt)
                    act_rows.append(
                        f'<div class="dm-rail-item">'
                        f'<div class="dm-file-row">{badge}'
                        f'<div style="min-width:0;">'
                        f'<div style="font-size:0.8rem;font-weight:600;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:175px;">{title_txt}</div>'
                        f'<div style="font-size:0.71rem;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:175px;">{sub_line}</div>'
                        f'</div></div></div>'
                    )
                st.markdown("".join(act_rows), unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div style="font-size:0.8rem;color:#64748B;padding:0.5rem 0;">No recent activity recorded yet.</div>',
                    unsafe_allow_html=True,
                )
