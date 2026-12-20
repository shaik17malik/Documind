import streamlit as st


def render_dashboard(
    documents: list,
    total_chunks: int,
    total_questions: int,
    last_status: str,
) -> None:
    """Render the main enterprise dashboard."""
    st.title("DocuMind — Enterprise Document Intelligence")
    st.markdown(
        "Upload PDFs and Word documents, ask natural-language questions, and receive "
        "**evidence-grounded answers with exact document & page citations**."
    )

    st.divider()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Uploaded Documents", len(documents))
    c2.metric("Indexed Documents", sum(1 for d in documents if d.get("status") == "Indexed"))
    c3.metric("Total Chunks", total_chunks)
    c4.metric("Questions Asked", total_questions)

    st.info(f"**Processing Status:** {last_status}")

    st.markdown("### Quick Actions")
    q1, q2, q3 = st.columns(3)
    with q1:
        if st.button("📤 Upload Documents", use_container_width=True, type="primary"):
            st.session_state["current_page"] = "Upload Documents"
            st.rerun()
    with q2:
        if st.button("💬 Open AI Chat Assistant", use_container_width=True):
            st.session_state["current_page"] = "AI Chat Assistant"
            st.rerun()
    with q3:
        if st.button("📚 View Document Library", use_container_width=True):
            st.session_state["current_page"] = "Document Library"
            st.rerun()

    if not documents:
        st.markdown("---")
        st.markdown(
            "#### Getting Started\n"
            "1. Go to **Upload Documents** and add one or more `.pdf` or `.docx` files.\n"
            "2. DocuMind extracts text, preserves PDF page numbers, chunks, and indexes them into **FAISS + BM25**.\n"
            "3. Open **AI Chat Assistant** to ask questions and inspect expandable source citations."
        )
