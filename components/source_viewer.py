import streamlit as st


def render_source_viewer() -> None:
    """Render the dedicated Source References inspector for the latest answer."""
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">RETRIEVAL EVIDENCE</div>
          <h1>Source explorer</h1>
          <p>Inspect the passages retrieved for your latest question and review the semantic, keyword, and hybrid relevance scores.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    citations = st.session_state.get("last_citations", [])

    if not citations:
        st.info("No source references yet. Ask a question in **AI Chat Assistant** to inspect retrieved evidence.")
        return

    st.markdown(f"Showing **{len(citations)}** retrieved evidence chunk(s) from the most recent query:")
    for idx, cit in enumerate(citations, start=1):
        with st.expander(f"{idx}. {cit['label']} — Score: {cit['hybrid_score']:.3f}", expanded=(idx == 1)):
            c1, c2, c3 = st.columns(3)
            c1.metric("Hybrid Score", f"{cit['hybrid_score']:.3f}")
            c2.metric("Semantic (FAISS)", f"{cit['semantic_score']:.3f}")
            c3.metric("Keyword (BM25)", f"{cit['keyword_score']:.3f}")
            st.markdown("**Extracted Text Snippet:**")
            st.text_area(
                "Snippet",
                value=cit["snippet"],
                height=160,
                disabled=True,
                key=f"src_snip_{idx}",
                label_visibility="collapsed",
            )
