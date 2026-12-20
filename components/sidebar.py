import streamlit as st

NAV_ITEMS = [
    "Dashboard",
    "Upload Documents",
    "Document Library",
    "AI Chat Assistant",
    "Source References",
    "Chat History",
    "System Monitoring",
    "Settings / About",
]


def render_sidebar(doc_count: int, chunk_count: int, llm_status: tuple[bool, str]) -> str:
    """Render enterprise sidebar navigation and quick status."""
    with st.sidebar:
        st.markdown("## 🧠 DocuMind")
        st.caption("Enterprise RAG Document Intelligence")
        st.divider()

        selected = st.radio(
            "Navigation",
            NAV_ITEMS,
            index=NAV_ITEMS.index(st.session_state.get("current_page", "Dashboard")),
            label_visibility="collapsed",
        )
        st.session_state["current_page"] = selected

        st.divider()
        st.markdown("### Quick Status")
        col1, col2 = st.columns(2)
        col1.metric("Documents", doc_count)
        col2.metric("Chunks", chunk_count)

        ok, msg = llm_status
        if ok:
            st.success(f"LLM: {msg}", icon="✅")
        else:
            st.warning(f"LLM: {msg}", icon="⚠️")

        if st.session_state.get("authenticated") and st.session_state.get("auth_enabled"):
            st.divider()
            if st.button("Logout", use_container_width=True):
                st.session_state["authenticated"] = False
                st.rerun()

    return selected
