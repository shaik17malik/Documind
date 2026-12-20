import streamlit as st

from core.memory import ConversationMemory
from core.rag_pipeline import RAGPipeline


def _citation_to_dict(c) -> dict:
    return {
        "label": c.format_label(),
        "doc_name": c.doc_name,
        "page_number": c.page_number,
        "snippet": c.snippet,
        "hybrid_score": c.hybrid_score,
        "semantic_score": c.semantic_score,
        "keyword_score": c.keyword_score,
    }


def _render_citations(citations: list[dict], key_prefix: str) -> None:
    if not citations:
        st.caption("No source passages were returned for this answer.")
        return

    with st.expander(f"View evidence · {len(citations)} source passage(s)", expanded=False):
        for idx, cit in enumerate(citations, start=1):
            st.markdown(
                f"""
                <div style="display:flex;align-items:center;justify-content:space-between;gap:12px">
                  <div class="dm-doc-title">{idx}. {cit['label']}</div>
                  <span class="dm-pill">Hybrid {cit['hybrid_score']:.3f}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption(cit["snippet"])
            score_cols = st.columns(3)
            score_cols[0].metric("Hybrid", f"{cit['hybrid_score']:.3f}")
            score_cols[1].metric("Semantic", f"{cit['semantic_score']:.3f}")
            score_cols[2].metric("Keyword", f"{cit['keyword_score']:.3f}")
            if idx < len(citations):
                st.divider()


def render_chat_interface(
    rag_pipeline: RAGPipeline,
    memory: ConversationMemory,
    documents: list,
) -> None:
    """Render DocuMind's conversational research workspace."""
    st.markdown(
        """
        <div class="dm-page-header">
          <div class="dm-eyebrow">ASK YOUR DOCUMENTS</div>
          <h1>AI workspace</h1>
          <p>Ask questions across your indexed files. DocuMind combines semantic and keyword retrieval
          and shows the document evidence behind its answers.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not documents:
        with st.container(border=True):
            st.markdown(
                """
                <div style="text-align:center;padding:2.2rem 1rem">
                  <div style="font-size:2.5rem;margin-bottom:.6rem">✦</div>
                  <div class="dm-doc-title" style="font-size:1.15rem">Your AI workspace is ready</div>
                  <div class="dm-muted" style="max-width:520px;margin:.5rem auto 0">
                    Upload and index PDF or Word documents first. Then ask questions and inspect cited evidence.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Upload your first documents", type="primary", use_container_width=True):
                st.session_state["current_page"] = "Upload Documents"
                st.rerun()
        return

    doc_options = {d["doc_name"]: d["doc_id"] for d in documents}
    toolbar_filter, toolbar_new, toolbar_clear = st.columns([4.2, 1.2, 1.2], gap="medium")
    with toolbar_filter:
        selected_names = st.multiselect(
            "Search within documents",
            options=list(doc_options.keys()),
            default=[],
            placeholder="All indexed documents",
            help="Leave empty to search across your entire document vault.",
            key="dm_chat_document_filter",
        )
    doc_ids_filter = [doc_options[name] for name in selected_names] if selected_names else None

    with toolbar_new:
        st.markdown("<div style='height:1.8rem'></div>", unsafe_allow_html=True)
        if st.button("＋ New chat", use_container_width=True, key="dm_new_chat"):
            memory.clear()
            st.session_state["last_citations"] = []
            st.rerun()
    with toolbar_clear:
        st.markdown("<div style='height:1.8rem'></div>", unsafe_allow_html=True)
        if st.button("Clear chat", use_container_width=True, key="dm_clear_chat"):
            memory.clear()
            st.session_state["last_citations"] = []
            st.rerun()

    st.markdown(
        f"""
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:.15rem 0 1rem">
          <span class="dm-pill">{len(documents)} indexed document(s)</span>
          <span class="dm-pill">Hybrid retrieval · FAISS + BM25</span>
          <span class="dm-muted">Evidence is included with each answer.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not memory.messages:
        with st.container(border=True):
            st.markdown(
                """
                <div style="padding:1.2rem .7rem;text-align:center">
                  <div class="dm-icon-tile" style="margin:0 auto .6rem">✦</div>
                  <div class="dm-doc-title" style="font-size:1.08rem">What would you like to understand?</div>
                  <div class="dm-muted">Ask a question about your documents to get started.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    for idx, msg in enumerate(memory.messages, start=1):
        with st.chat_message(msg.role):
            st.markdown(msg.content)
            if msg.role == "assistant" and msg.citations:
                _render_citations(msg.citations, f"history_{idx}")
            if msg.latency_ms is not None and msg.role == "assistant":
                st.caption(f"Response generated in {msg.latency_ms / 1000:.2f}s")

    if prompt := st.chat_input("Ask a question about your uploaded documents…"):
        memory.add_user_message(prompt)

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching your documents and preparing an evidence-based answer…"):
                resp = rag_pipeline.answer_question(
                    question=prompt,
                    memory=memory,
                    top_k=st.session_state.get("top_k", 5),
                    threshold=st.session_state.get("similarity_threshold", 0.25),
                    doc_ids_filter=doc_ids_filter,
                )

            st.markdown(resp.answer)
            citation_dicts = [_citation_to_dict(c) for c in resp.citations]
            _render_citations(citation_dicts, f"latest_{st.session_state.get('total_questions', 0)}")
            st.caption(
                f"Total {resp.total_time_ms / 1000:.2f}s"
                f" · Retrieval {resp.retrieval_time_ms:.0f} ms"
                f" · Generation {resp.generation_time_ms:.0f} ms"
            )

        memory.add_assistant_message(
            content=resp.answer,
            citations=citation_dicts,
            latency_ms=resp.total_time_ms,
        )
        st.session_state["total_questions"] = st.session_state.get("total_questions", 0) + 1
        st.session_state["last_retrieval_ms"] = resp.retrieval_time_ms
        st.session_state["last_generation_ms"] = resp.generation_time_ms
        st.session_state["last_citations"] = citation_dicts
