import html
import streamlit as st

from components.styles import navigate_to
from core.memory import ConversationMemory


def _build_markdown_transcript(memory: ConversationMemory) -> str:
    lines = ["# DocuMind Conversation Transcript\n"]
    for idx, msg in enumerate(memory.messages, start=1):
        role = "User" if msg.role == "user" else "DocuMind AI"
        lines.append(f"## {idx}. {role}\n\n{msg.content}\n")
        if msg.citations:
            lines.append("**Sources:** " + ", ".join(c["label"] for c in msg.citations) + "\n")
        lines.append("---\n")
    return "\n".join(lines)


def render_chat_history(memory: ConversationMemory) -> None:
    """Render Conversation History with search, Markdown export, and citation badges."""
    st.markdown(
        '<div style="margin-bottom:1rem;">'
        '<h1 class="dm-page-title">Conversation History</h1>'
        '<p class="dm-page-sub">Review multi-turn questions, grounded answers, and cited sources from your current session.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    if not memory.messages:
        with st.container(border=True):
            st.info("No conversation history yet. Start asking questions in **AI Workspace**.")
            if st.button("Open AI Workspace", icon=":material/auto_awesome:", type="primary", key="hist_empty_ai"):
                navigate_to("AI Workspace")
                st.rerun()
        return

    with st.container(border=True):
        c_search, c_exp, c_clr = st.columns([2.5, 1.1, 1.0], gap="small")
        with c_search:
            q = st.text_input(
                "Filter history",
                placeholder="Search conversation messages...",
                label_visibility="collapsed",
                key="hist_filter_input",
            ).strip().lower()
        with c_exp:
            st.download_button(
                "Export Markdown",
                data=_build_markdown_transcript(memory),
                file_name="documind_conversation.md",
                mime="text/markdown",
                icon=":material/download:",
                use_container_width=True,
                key="hist_export_btn",
            )
        with c_clr:
            if st.button("Clear History", icon=":material/delete_sweep:", use_container_width=True, key="hist_clear_btn"):
                memory.clear()
                st.rerun()

    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    shown = 0
    for idx, msg in enumerate(memory.messages, start=1):
        if q and q not in msg.content.lower():
            continue
        shown += 1
        is_user = msg.role == "user"
        role_label = "User Query" if is_user else "DocuMind AI Response"
        badge_bg = "#F1F5F9" if is_user else "#EFF6FF"
        badge_fg = "#334155" if is_user else "#2563EB"

        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.45rem;">'
                f'<span style="font-size:0.74rem;font-weight:700;padding:0.18rem 0.6rem;border-radius:999px;background:{badge_bg};color:{badge_fg};">'
                f'{idx}. {html.escape(role_label)}</span>'
                + (
                    f'<span style="font-size:0.74rem;color:#64748B;">{msg.latency_ms / 1000:.2f}s</span>'
                    if msg.latency_ms is not None
                    else ""
                )
                + '</div>',
                unsafe_allow_html=True,
            )
            st.markdown(msg.content)
            if msg.citations:
                st.caption("Sources: " + ", ".join(c["label"] for c in msg.citations))

    if shown == 0:
        with st.container(border=True):
            st.info("No messages match your search query.")
