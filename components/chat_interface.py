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


def render_chat_interface(
    rag_pipeline: RAGPipeline,
    memory: ConversationMemory,
    documents: list,
) -> None:
    """Render the conversational AI Chat Assistant with expandable source citations."""
    st.title("AI Chat Assistant")

    if not documents:
        st.warning("No documents are indexed yet. Please upload documents first.")
        return

    # Controls bar: document filter, New Chat, Clear Chat
    col_filter, col_new, col_clear = st.columns([3, 1, 1])
    doc_options = {d["doc_name"]: d["doc_id"] for d in documents}
    with col_filter:
        selected_names = st.multiselect(
            "Filter by documents (leave empty to search all)",
            options=list(doc_options.keys()),
            default=[],
        )
    doc_ids_filter = [doc_options[n] for n in selected_names] if selected_names else None

    with col_new:
        st.write("")
        if st.button("🆕 New Chat", use_container_width=True):
            memory.clear()
            st.rerun()
    with col_clear:
        st.write("")
        if st.button("🧹 Clear Chat", use_container_width=True):
            memory.clear()
            st.rerun()

    # Render existing messages
    for msg in memory.messages:
        with st.chat_message(msg.role):
            st.markdown(msg.content)
            if msg.role == "assistant" and msg.citations:
                with st.expander(f"📄 View {len(msg.citations)} Source Citation(s)"):
                    for cit in msg.citations:
                        st.markdown(f"**{cit['label']}** (Relevance: `{cit['hybrid_score']:.2f}`)")
                        st.caption(cit["snippet"])
                        st.divider()
            if msg.latency_ms is not None:
                st.caption(f"⏱️ Response time: {msg.latency_ms / 1000:.2f}s")

    # Chat input
    if prompt := st.chat_input("Ask a question about your uploaded documents..."):
        memory.add_user_message(prompt)
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching documents and generating grounded answer..."):
                resp = rag_pipeline.answer_question(
                    question=prompt,
                    memory=memory,
                    top_k=st.session_state.get("top_k", 5),
                    threshold=st.session_state.get("similarity_threshold", 0.25),
                    doc_ids_filter=doc_ids_filter,
                )

            st.markdown(resp.answer)
            cit_dicts = [_citation_to_dict(c) for c in resp.citations]
            if cit_dicts:
                with st.expander(f"📄 View {len(cit_dicts)} Source Citation(s)"):
                    for cit in cit_dicts:
                        st.markdown(f"**{cit['label']}** (Relevance: `{cit['hybrid_score']:.2f}`)")
                        st.caption(cit["snippet"])
                        st.divider()

            st.caption(
                f"⏱️ Total: {resp.total_time_ms / 1000:.2f}s "
                f"(Retrieval: {resp.retrieval_time_ms:.0f}ms | Generation: {resp.generation_time_ms:.0f}ms)"
            )

        memory.add_assistant_message(
            content=resp.answer,
            citations=cit_dicts,
            latency_ms=resp.total_time_ms,
        )
        st.session_state["total_questions"] = st.session_state.get("total_questions", 0) + 1
        st.session_state["last_retrieval_ms"] = resp.retrieval_time_ms
        st.session_state["last_generation_ms"] = resp.generation_time_ms
        st.session_state["last_citations"] = cit_dicts
