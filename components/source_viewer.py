import streamlit as st

from components.styles import navigate_to


def render_source_viewer() -> None:
    """Render the Source Explorer inspector for the latest RAG answer citations."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">Source Explorer</h1>'
        '<p class="dm-page-sub">Inspect hybrid, semantic (FAISS), and keyword (BM25) scores for retrieved evidence.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    citations = st.session_state.get("last_citations", [])

    if not citations:
        with st.container(border=True):
            st.info("No source references yet. Ask a question in **AI Workspace** to inspect retrieved evidence.")
            if st.button("Open AI Workspace", icon=":material/auto_awesome:", type="primary", key="src_goto_ai"):
                navigate_to("AI Workspace")
                st.rerun()
        return

    unique_docs = len({c["doc_name"] for c in citations})
    top_score = max(c["hybrid_score"] for c in citations)

    m1, m2, m3 = st.columns(3, gap="medium")
    m1.metric("Retrieved Chunks", len(citations))
    m2.metric("Top Hybrid Score", f"{top_score:.3f}")
    m3.metric("Referenced Documents", unique_docs)

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    for idx, cit in enumerate(citations, start=1):
        with st.expander(f"{idx}. {cit['label']} — Hybrid Score: {cit['hybrid_score']:.3f}", expanded=(idx == 1)):
            c1, c2, c3 = st.columns(3)
            c1.metric("Hybrid Score", f"{cit['hybrid_score']:.3f}")
            c2.metric("Semantic (FAISS)", f"{cit['semantic_score']:.3f}")
            c3.metric("Keyword (BM25)", f"{cit['keyword_score']:.3f}")
            st.progress(min(1.0, max(0.0, float(cit["hybrid_score"]))))
            st.markdown("**Extracted Text Snippet:**")
            st.text_area(
                "Snippet",
                value=cit["snippet"],
                height=160,
                disabled=True,
                key=f"src_snip_{idx}",
                label_visibility="collapsed",
            )
