import html
import streamlit as st

from components.icons import lucide_svg
from components.styles import navigate_to, render_brand_logo_svg

NAV_ITEMS = [
    "Dashboard",
    "Document Vault",
    "Upload Documents",
    "AI Workspace",
    "Source Explorer",
    "Conversation History",
    "Analytics",
    "Settings",
]


def render_sidebar(doc_count: int, chunk_count: int, llm_status: tuple[bool, str]) -> str:
    """Render fixed enterprise sidebar with button navigation, Lucide icons, AI Copilot card, and profile footer."""
    with st.sidebar:
        logo_svg = render_brand_logo_svg(size=32)
        st.markdown(
            f"""
<div style="display:flex;align-items:center;gap:0.65rem;padding:0.2rem 0.25rem 0.9rem 0.25rem;border-bottom:1px solid #F1F5F9;margin-bottom:0.65rem;">
  {logo_svg}
  <div style="min-width:0;">
    <div style="font-size:1.05rem;font-weight:800;color:#0F172A;letter-spacing:-0.02em;line-height:1.15;">DocuMind</div>
    <div style="font-size:0.7rem;font-weight:500;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">Document Intelligence Workspace</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        current = st.session_state.get("current_page", "Dashboard")
        if current not in NAV_ITEMS:
            current = "Dashboard"
            st.session_state["current_page"] = current

        with st.container(key="dm_sidebar_nav"):
            for idx, item in enumerate(NAV_ITEMS):
                is_active = current == item
                if st.button(
                    item,
                    key=f"nav_{idx}",
                    type=("primary" if is_active else "secondary"),
                    use_container_width=True,
                ):
                    navigate_to(item)
                    st.rerun()

        st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

        # Compact AI Copilot Card matching reference sidebar
        spark_svg = lucide_svg("sparkles", size=15, color="#2563EB", stroke_width=2.0)
        st.markdown(
            f"""
<div style="background:linear-gradient(160deg,#EFF6FF 0%,#FFFFFF 100%);border:1px solid #DBEAFE;border-radius:15px;padding:0.88rem 0.88rem 0.72rem 0.88rem;box-shadow:0 3px 12px rgba(37,99,235,0.05);">
  <div style="display:flex;align-items:center;gap:0.48rem;margin-bottom:0.38rem;">
    <span style="width:24px;height:24px;border-radius:8px;background:#DBEAFE;display:inline-flex;align-items:center;justify-content:center;">{spark_svg}</span>
    <span style="font-size:0.86rem;font-weight:700;color:#0F172A;">AI Copilot</span>
    <span style="margin-left:auto;font-size:0.68rem;font-weight:700;color:#2563EB;background:#FFFFFF;border:1px solid #DBEAFE;padding:0.1rem 0.45rem;border-radius:999px;">{doc_count} docs</span>
  </div>
  <div style="font-size:0.75rem;color:#64748B;line-height:1.45;margin-bottom:0.1rem;">
    Ask, analyze and retrieve verified information across {chunk_count} indexed chunk(s).
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
        if st.button("Open AI Workspace →", use_container_width=True, key="sidebar_copilot_btn"):
            navigate_to("AI Workspace")
            st.rerun()

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

        # User Profile Footer
        user_name = st.session_state.get("current_user", "admin")
        initials = "".join(p[0].upper() for p in user_name.split()[:2]) or "AD"
        role_label = "Workspace Admin" if st.session_state.get("auth_enabled") else "Demo Workspace"

        st.markdown(
            f"""
<div style="display:flex;align-items:center;gap:0.6rem;padding:0.6rem 0.4rem 0.42rem 0.4rem;border-top:1px solid #EEF2F7;">
  <div style="width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#2563EB,#38BDF8);color:#FFFFFF;display:flex;align-items:center;justify-content:center;font-size:0.78rem;font-weight:700;flex-shrink:0;">{html.escape(initials)}</div>
  <div style="min-width:0;flex:1;">
    <div style="font-size:0.83rem;font-weight:700;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{html.escape(user_name)}</div>
    <div style="font-size:0.71rem;color:#64748B;">{html.escape(role_label)}</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
        btn_label = "Sign Out" if st.session_state.get("auth_enabled") else "Switch Account"
        if st.button(btn_label, icon=":material/logout:", use_container_width=True, key="sidebar_logout_btn"):
            st.session_state["authenticated"] = False
            st.rerun()

    return st.session_state.get("current_page", "Dashboard")
