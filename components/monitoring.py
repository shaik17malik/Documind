import psutil
import streamlit as st


def render_monitoring(
    doc_count: int,
    chunk_count: int,
    total_questions: int,
    last_status: str,
) -> None:
    """Render real-time CPU, RAM, and RAG pipeline telemetry."""
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">WORKSPACE HEALTH</div>
          <h1>System insights</h1>
          <p>Review application resource usage, document indexing totals, and the latest retrieval and answer-generation performance.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cpu_pct = psutil.cpu_percent(interval=0.2)
    mem = psutil.virtual_memory()
    ram_used_gb = mem.used / (1024**3)
    ram_total_gb = mem.total / (1024**3)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("CPU Usage", f"{cpu_pct:.1f}%")
    c2.metric("RAM Usage", f"{mem.percent:.1f}%", f"{ram_used_gb:.1f} / {ram_total_gb:.1f} GB")
    c3.metric("Indexed Documents", doc_count)
    c4.metric("Indexed Chunks", chunk_count)

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Questions Asked", total_questions)
    ret_ms = st.session_state.get("last_retrieval_ms")
    gen_ms = st.session_state.get("last_generation_ms")
    m2.metric("Last Retrieval Latency", f"{ret_ms:.0f} ms" if ret_ms is not None else "N/A")
    m3.metric("Last Generation Latency", f"{gen_ms:.0f} ms" if gen_ms is not None else "N/A")

    st.info(f"**Document Processing Status:** {last_status}")
