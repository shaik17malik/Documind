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


def _inject_workspace_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
          --dm-bg: #F7FAF8; --dm-teal: #147D73; --dm-teal-dark: #0F655E;
          --dm-teal-soft: #E8F4F1; --dm-ink: #183532; --dm-muted: #71827E;
          --dm-border: #E3ECE8;
        }
        .stApp { background: var(--dm-bg); color: var(--dm-ink); }
        [data-testid="stHeader"] { background: rgba(247,250,248,.94); }
        [data-testid="stMainBlockContainer"] { max-width: 1420px; padding-top: 1.8rem; padding-bottom: 3rem; }
        [data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid var(--dm-border); }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
        [data-testid="stSidebar"] [role="radiogroup"] { gap: .25rem; }
        [data-testid="stSidebar"] [role="radiogroup"] label { border-radius: 11px; padding: .55rem .7rem; color: #536560; }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #F0F7F5; }
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: var(--dm-teal-soft); color: var(--dm-teal-dark); font-weight: 700; }
        [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }
        h1,h2,h3 { color: var(--dm-ink) !important; letter-spacing: -.025em; }
        h1 { font-weight: 760 !important; }
        [data-testid="stMetric"] { background:#FFF; border:1px solid var(--dm-border); border-radius:15px; padding:1rem; box-shadow:0 3px 14px rgba(20,65,56,.035); }
        [data-testid="stMetricLabel"] { color:var(--dm-muted) !important; }
        [data-testid="stMetricValue"] { color:var(--dm-ink) !important; font-weight:750; }
        [data-testid="stVerticalBlockBorderWrapper"] { border-color:var(--dm-border) !important; border-radius:16px !important; background:#FFF; }
        .stButton>button,.stDownloadButton>button { border-radius:11px; min-height:2.55rem; font-weight:650; border-color:var(--dm-border); }
        .stButton>button[kind="primary"] { background:var(--dm-teal); border-color:var(--dm-teal); color:#FFF; }
        .stButton>button[kind="primary"]:hover { background:var(--dm-teal-dark); border-color:var(--dm-teal-dark); }
        .dm-eyebrow { color:var(--dm-teal); text-transform:uppercase; font-size:.72rem; font-weight:800; letter-spacing:.12em; margin-bottom:.45rem; }
        .dm-subtitle { color:var(--dm-muted); font-size:1rem; line-height:1.6; }
        .dm-hero { background:linear-gradient(115deg,#FFF 0%,#EFF8F5 100%); border:1px solid var(--dm-border); border-radius:22px; padding:1.55rem 1.7rem; margin:.25rem 0 1.3rem; }
        .dm-hero h1 { margin:0 0 .45rem; font-size:clamp(1.75rem,3vw,2.4rem); }
        .dm-pill { display:inline-block; border-radius:99px; padding:.3rem .65rem; background:var(--dm-teal-soft); color:var(--dm-teal-dark); font-size:.75rem; font-weight:750; }
        .dm-section-title { font-size:1.05rem; font-weight:750; color:var(--dm-ink); margin:.7rem 0 .8rem; }
        .dm-doc-title { color:var(--dm-ink); font-size:.98rem; font-weight:700; overflow-wrap:anywhere; }
        .dm-muted { color:var(--dm-muted); font-size:.83rem; }
        .dm-icon-tile { display:inline-flex; width:40px; height:40px; align-items:center; justify-content:center; background:var(--dm-teal-soft); border-radius:12px; font-size:1.2rem; margin-bottom:.5rem; }
        @media(max-width:760px) { [data-testid="stMainBlockContainer"] { padding:1rem .8rem 2rem; } .dm-hero { padding:1.1rem; } }
        </style>
        """,
        unsafe_allow_html=True,
    )


def inject_workspace_styles() -> None:
    """Public style hook used by the login screen and workspace pages."""
    _inject_workspace_styles()


def render_sidebar(doc_count: int, chunk_count: int, llm_status: tuple[bool, str]) -> str:
    """Render DocuMind's paperless, document-first workspace navigation."""
    _inject_workspace_styles()
    with st.sidebar:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:11px;margin:.15rem 0">
              <div style="width:42px;height:42px;border-radius:13px;background:#E8F4F1;display:grid;place-items:center;font-size:22px">📄</div>
              <div><div style="font-size:1.26rem;font-weight:800;color:#183532;line-height:1.1">DocuMind</div>
              <div style="font-size:.72rem;color:#71827E;margin-top:4px">Document intelligence workspace</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
        selected = st.radio(
            "Workspace",
            NAV_ITEMS,
            index=NAV_ITEMS.index(st.session_state.get("current_page", "Dashboard")),
            label_visibility="collapsed",
            format_func=lambda item: {
                "Dashboard": "⌂  Overview",
                "Upload Documents": "＋  Upload documents",
                "Document Library": "▤  Document vault",
                "AI Chat Assistant": "✦  AI workspace",
                "Source References": "⌕  Source explorer",
                "Chat History": "◷  Conversation history",
                "System Monitoring": "▥  System insights",
                "Settings / About": "⚙  Settings",
            }.get(item, item),
        )
        st.session_state["current_page"] = selected
        st.markdown("<div style='height:14px;border-top:1px solid #E3ECE8'></div>", unsafe_allow_html=True)
        st.caption("WORKSPACE STATUS")
        c1, c2 = st.columns(2)
        c1.metric("Documents", doc_count)
        c2.metric("Indexed chunks", chunk_count)
        ok, msg = llm_status
        if ok:
            st.success(f"AI provider ready · {msg}", icon="✓")
        else:
            st.info(f"AI provider · {msg}", icon="ⓘ")
        if st.session_state.get("authenticated") and st.session_state.get("auth_enabled"):
            if st.button("↪  Sign out", use_container_width=True):
                st.session_state["authenticated"] = False
                st.rerun()
    return selected
