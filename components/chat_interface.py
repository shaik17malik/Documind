from typing import Optional
import streamlit as st

from components.styles import navigate_to
from core.document_processor import DocumentProcessor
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
    processor: Optional[DocumentProcessor] = None,
) -> None:
    """Render the AI Workspace conversational RAG interface with grounded source citations."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">AI Workspace</h1>'
        '<p class="dm-page-sub">Ask natural-language questions and verify every answer against retrieved document citations.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    if not documents:
        with st.container(border=True):
            st.warning("No documents are indexed yet. Upload PDF or Word documents first to query your knowledge base.")
            if st.button("Upload Documents", icon=":material/upload:", type="primary", key="ai_empty_upload"):
                navigate_to("Upload Documents")
                st.rerun()
        return

    with st.container(border=True):
        col_filter, col_new, col_clear = st.columns([3.2, 1, 1], gap="small")
        doc_options = {d["doc_name"]: d["doc_id"] for d in documents}
        preselected = [
            name for name in st.session_state.get("chat_doc_filter", []) if name in doc_options
        ]
        with col_filter:
            selected_names = st.multiselect(
                "Filter by documents (leave empty to search all)",
                options=list(doc_options.keys()),
                default=preselected,
                key="ai_doc_multiselect",
            )
            st.session_state["chat_doc_filter"] = selected_names
        doc_ids_filter = [doc_options[n] for n in selected_names] if selected_names else None

        with col_new:
            st.markdown("<div style='height:1.65rem;'></div>", unsafe_allow_html=True)
            if st.button("New Chat", icon=":material/add_comment:", use_container_width=True, key="ai_new_chat"):
                memory.clear()
                st.rerun()
        with col_clear:
            st.markdown("<div style='height:1.65rem;'></div>", unsafe_allow_html=True)
            if st.button("Clear Chat", icon=":material/delete_sweep:", use_container_width=True, key="ai_clear_chat"):
                memory.clear()
                st.rerun()

    if not memory.messages:
        with st.container(border=True):
            st.markdown("**Ready to analyze your knowledge base**")
            st.caption(
                f"Searching across {len(selected_names) if selected_names else len(documents)} "
                "document(s). Every response cites exact source files and page numbers."
            )

    for idx, msg in enumerate(memory.messages):
        with st.chat_message(msg.role):
            st.markdown(msg.content)
            if msg.role == "assistant" and msg.citations:
                with st.expander(f"View {len(msg.citations)} Source Citation(s)"):
                    for cit in msg.citations:
                        st.markdown(f"**{cit['label']}** (Relevance: `{cit['hybrid_score']:.2f}`)")
                        st.caption(cit["snippet"])
                        st.divider()
            if msg.latency_ms is not None:
                st.caption(f"Response time: {msg.latency_ms / 1000:.2f}s")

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
                with st.expander(f"View {len(cit_dicts)} Source Citation(s)"):
                    for cit in cit_dicts:
                        st.markdown(f"**{cit['label']}** (Relevance: `{cit['hybrid_score']:.2f}`)")
                        st.caption(cit["snippet"])
                        st.divider()

            st.caption(
                f"Total: {resp.total_time_ms / 1000:.2f}s "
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

        if processor is not None:
            cited_docs = list({c["doc_name"] for c in cit_dicts})
            if cited_docs:
                processor.record_document_access(cited_docs)
            q_preview = prompt[:48] + ("..." if len(prompt) > 48 else "")
            processor.activity_logger.log_event(
                event_type="question",
                title=f"Asked: {q_preview}",
                detail=f"{len(cit_dicts)} citation(s) · {resp.total_time_ms / 1000:.2f}s",
                doc_name=cited_docs[0] if cited_docs else None,
            )
