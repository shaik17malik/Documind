import html
from typing import Any, Dict, List, Optional
import psutil
import streamlit as st

from components.styles import file_badge_html, render_kpi_card_html


def render_monitoring(
    doc_count: int,
    chunk_count: int,
    total_questions: int,
    last_status: str,
    documents: Optional[List[Dict[str, Any]]] = None,
    activity_events: Optional[List[Dict[str, Any]]] = None,
) -> None:
    """Render Analytics & System Monitoring with host telemetry, RAG latency, and activity log."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">Analytics</h1>'
        '<p class="dm-page-sub">Monitor host resource utilization, knowledge coverage, and RAG retrieval latency.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    cpu_pct = psutil.cpu_percent(interval=0.15)
    mem = psutil.virtual_memory()
    ram_used_gb = mem.used / (1024**3)
    ram_total_gb = mem.total / (1024**3)

    k1 = render_kpi_card_html("CPU Usage", f"{cpu_pct:.1f}%", "Live processor load", "cpu", "blue")
    k2 = render_kpi_card_html(
        "RAM Usage",
        f"{mem.percent:.1f}%",
        f"{ram_used_gb:.1f} / {ram_total_gb:.1f} GB",
        "database",
        "purple",
    )
    k3 = render_kpi_card_html("Indexed Documents", f"{doc_count:,}", "Active in Document Vault", "file-text", "green")
    k4 = render_kpi_card_html("Knowledge Chunks", f"{chunk_count:,}", "FAISS + BM25 vectors", "layers", "amber")
    st.markdown(f'<div class="dm-kpi-grid">{k1}{k2}{k3}{k4}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:0.85rem;'></div>", unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3, gap="medium")
    m1.metric("Questions Asked", total_questions)
    ret_ms = st.session_state.get("last_retrieval_ms")
    gen_ms = st.session_state.get("last_generation_ms")
    m2.metric("Last Retrieval Latency", f"{ret_ms:.0f} ms" if ret_ms is not None else "N/A")
    m3.metric("Last Generation Latency", f"{gen_ms:.0f} ms" if gen_ms is not None else "N/A")

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.4, 1.6], gap="medium")
    with col_left:
        with st.container(border=True):
            st.markdown('<div style="font-size:0.95rem;font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Index &amp; Status Overview</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div style="font-size:0.82rem;color:#475569;background:#F8FAFC;border:1px solid #EEF2F7;border-radius:10px;padding:0.65rem 0.8rem;margin-bottom:0.75rem;">'
                f'<strong>Last Processing Status:</strong> {html.escape(last_status)}</div>',
                unsafe_allow_html=True,
            )
            docs = documents or []
            if docs:
                pdf_n = sum(1 for d in docs if (d.get("file_type") or "").lower() == "pdf")
                docx_n = sum(1 for d in docs if (d.get("file_type") or "").lower() == "docx")
                avg_chunks = round(chunk_count / len(docs), 1)
                st.markdown(
                    f"- **PDF Files:** {pdf_n}\n"
                    f"- **Word (.docx) Files:** {docx_n}\n"
                    f"- **Average Chunks per Document:** {avg_chunks}"
                )
            else:
                st.caption("Upload documents to view document format distribution.")

    with col_right:
        with st.container(border=True):
            st.markdown('<div style="font-size:0.95rem;font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Full Activity Log</div>', unsafe_allow_html=True)
            events = activity_events or []
            if not events:
                st.caption("No workspace activity recorded yet.")
            else:
                rows_html = []
                for ev in events[:12]:
                    ft = ev.get("file_type") or "pdf"
                    etype = ev.get("event_type", "indexed")
                    if etype == "error":
                        badge = '<span class="dm-file-icon" style="background:#FEE2E2;color:#DC2626;">ERR</span>'
                    elif etype == "deleted":
                        badge = '<span class="dm-file-icon" style="background:#FEF3C7;color:#B45309;">DEL</span>'
                    elif etype == "question":
                        badge = '<span class="dm-file-icon" style="background:#EFF6FF;color:#2563EB;">RAG</span>'
                    else:
                        badge = file_badge_html(ft)
                    rows_html.append(
                        f'<div class="dm-rail-item">'
                        f'<div class="dm-file-row">{badge}'
                        f'<div style="min-width:0;">'
                        f'<div style="font-size:0.82rem;font-weight:600;color:#0F172A;">{html.escape(ev.get("title", ""))}</div>'
                        f'<div style="font-size:0.73rem;color:#64748B;">{html.escape(ev.get("detail", ""))} · {html.escape(str(ev.get("timestamp", ""))[:19].replace("T", " "))}</div>'
                        f'</div></div></div>'
                    )
                st.markdown("".join(rows_html), unsafe_allow_html=True)
