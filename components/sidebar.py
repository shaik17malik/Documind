from html import escape

import streamlit as st


NAV_ITEMS = [
    ("Dashboard", "⌂", "Overview"),
    ("Upload Documents", "＋", "Upload documents"),
    ("Document Library", "▤", "Document vault"),
    ("AI Chat Assistant", "✦", "AI workspace"),
    ("Source References", "⌕", "Source explorer"),
    ("Chat History", "◷", "Conversation history"),
    ("System Monitoring", "▥", "System insights"),
    ("Settings / About", "⚙", "Settings"),
]


def _inject_workspace_styles() -> None:
    """Apply one high-contrast visual system to every DocuMind page."""
    st.markdown(
        """
        <style>
        :root {
          --dm-bg: #F4F7F5;
          --dm-surface: #FFFFFF;
          --dm-surface-soft: #F8FBF9;
          --dm-teal: #147D73;
          --dm-teal-dark: #0D655D;
          --dm-teal-soft: #E6F3EF;
          --dm-ink: #173A35;
          --dm-text: #405650;
          --dm-muted: #71827C;
          --dm-border: #DDE8E3;
          --dm-shadow: 0 8px 28px rgba(22, 59, 50, .055);
        }

        html, body, [class*="css"] {
          font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .stApp, [data-testid="stAppViewContainer"] {
          background: var(--dm-bg);
          color: var(--dm-ink);
        }
        [data-testid="stHeader"] {
          background: rgba(244, 247, 245, .94);
        }
        [data-testid="stMainBlockContainer"] {
          max-width: 1360px;
          padding: 2.1rem 2.35rem 3.5rem;
        }
        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }

        h1, h2, h3, h4 {
          color: var(--dm-ink) !important;
          letter-spacing: -.035em;
        }
        h1 { font-size: clamp(2rem, 3vw, 2.65rem) !important; font-weight: 800 !important; }
        h2 { font-weight: 760 !important; }
        p, label, [data-testid="stCaptionContainer"] {
          color: var(--dm-text);
        }
        .dm-eyebrow {
          color: #147D73 !important;
          text-transform: uppercase;
          font-size: .72rem;
          font-weight: 850;
          letter-spacing: .14em;
          margin: 0 0 .6rem;
        }
        .dm-subtitle {
          color: #64766F !important;
          font-size: 1rem;
          line-height: 1.7;
          max-width: 900px;
          margin-bottom: 1.1rem;
        }
        .dm-page-header { margin: 0 0 1.3rem; }
        .dm-page-header h1 { margin: 0 0 .45rem; }
        .dm-page-header p { margin: 0; color: var(--dm-muted); line-height: 1.65; }
        .dm-hero {
          background: linear-gradient(112deg, #FFFFFF 0%, #EDF7F3 100%);
          border: 1px solid var(--dm-border);
          border-radius: 22px;
          padding: 1.7rem 1.9rem;
          margin: .2rem 0 1.5rem;
          box-shadow: var(--dm-shadow);
        }
        .dm-hero h1 { margin: .35rem 0 .55rem; font-size: clamp(1.8rem, 3vw, 2.45rem) !important; }
        .dm-pill {
          display: inline-flex;
          align-items: center;
          border-radius: 999px;
          padding: .34rem .7rem;
          background: var(--dm-teal-soft);
          color: var(--dm-teal-dark) !important;
          font-size: .74rem;
          font-weight: 800;
        }
        .dm-section-title {
          color: var(--dm-ink);
          font-size: 1.04rem;
          font-weight: 800;
          margin: .7rem 0 .8rem;
        }
        .dm-doc-title { color: var(--dm-ink); font-size: .98rem; font-weight: 750; overflow-wrap: anywhere; }
        .dm-muted { color: #71827C !important; font-size: .84rem; line-height: 1.55; }
        .dm-icon-tile {
          display: inline-flex;
          width: 42px; height: 42px;
          align-items: center; justify-content: center;
          background: var(--dm-teal-soft);
          color: var(--dm-teal-dark);
          border-radius: 13px;
          font-size: 1.2rem;
          margin-bottom: .5rem;
        }

        /* Sidebar: use real buttons rather than Streamlit radio dots. */
        [data-testid="stSidebar"] {
          background: #FFFFFF !important;
          border-right: 1px solid var(--dm-border);
          min-width: 286px !important;
          max-width: 286px !important;
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.35rem; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--dm-muted); }
        [data-testid="stSidebar"] [data-testid="stButton"] { margin: 0 0 .34rem; }
        [data-testid="stSidebar"] [data-testid="stButton"] button {
          width: 100%;
          min-height: 2.72rem;
          justify-content: flex-start !important;
          text-align: left !important;
          padding: .55rem .8rem;
          border-radius: 11px;
          border: 1px solid transparent;
          background: transparent;
          color: #52645E;
          font-size: .91rem;
          font-weight: 620;
          box-shadow: none;
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button:hover {
          background: #F1F7F4;
          border-color: #E3EEE9;
          color: var(--dm-teal-dark);
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
          background: #E6F3EF !important;
          border-color: #D7EAE3 !important;
          color: #0D655D !important;
          font-weight: 800 !important;
        }
        .dm-sidebar-brand {
          display: flex; align-items: center; gap: 12px;
          padding: .15rem .1rem .25rem;
        }
        .dm-sidebar-logo {
          display: grid; place-items: center;
          width: 46px; height: 46px; flex: 0 0 46px;
          border-radius: 14px; background: #E6F3EF; font-size: 23px;
        }
        .dm-sidebar-name { color: #173A35; font-size: 1.25rem; font-weight: 850; line-height: 1.1; }
        .dm-sidebar-sub { color: #7A8983; font-size: .70rem; margin-top: 5px; }
        .dm-sidebar-divider { height: 1px; background: #E5ECE8; margin: 1rem 0; }
        .dm-sidebar-label { color: #82918B; font-size: .68rem; font-weight: 850; letter-spacing: .12em; margin: .1rem 0 .7rem; }
        .dm-sidebar-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }
        .dm-sidebar-stat {
          border: 1px solid #E2EBE7; border-radius: 14px;
          padding: .85rem .75rem; background: #FFFFFF;
        }
        .dm-sidebar-stat-label { color: #778781; font-size: .72rem; line-height: 1.3; }
        .dm-sidebar-stat-value { color: #173A35; font-size: 1.55rem; line-height: 1.2; font-weight: 850; margin-top: .28rem; }
        .dm-provider {
          margin-top: .85rem; padding: .75rem .8rem;
          border-radius: 12px; background: #F4F8F6;
          border: 1px solid #E5ECE8; color: #51645D;
          font-size: .76rem; line-height: 1.45;
        }
        .dm-provider strong { color: #24463E; }
        .dm-provider-dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 6px; background: #D69A3B; }
        .dm-provider-dot.ok { background: #269A70; }

        /* Cards, metrics, forms and controls. */
        [data-testid="stVerticalBlockBorderWrapper"] {
          background: #FFFFFF;
          border: 1px solid var(--dm-border) !important;
          border-radius: 17px !important;
          box-shadow: 0 3px 16px rgba(20, 65, 56, .035);
        }
        [data-testid="stMetric"] {
          background: #FFFFFF;
          border: 1px solid var(--dm-border);
          border-radius: 15px;
          padding: 1rem 1.05rem;
          box-shadow: 0 3px 14px rgba(20,65,56,.035);
        }
        [data-testid="stMetricLabel"] { color: #74847D !important; }
        [data-testid="stMetricValue"] { color: #173A35 !important; font-weight: 820; }
        .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
          min-height: 2.55rem;
          border-radius: 11px;
          border: 1px solid #DCE8E2;
          color: #31564D;
          font-weight: 700;
          background: #FFFFFF;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
          border-color: #A8CFC1;
          color: #0D655D;
          background: #F5FAF7;
        }
        .stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] button[kind="primary"] {
          background: #147D73 !important;
          border-color: #147D73 !important;
          color: #FFFFFF !important;
        }
        .stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
          background: #0D655D !important;
          border-color: #0D655D !important;
        }
        [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
          border-radius: 10px !important;
          border-color: #D9E5DF !important;
          background: #FFFFFF !important;
          color: #203F38 !important;
        }
        [data-testid="stTextInput"] label, [data-testid="stTextArea"] label,
        [data-testid="stSelectbox"] label, [data-testid="stMultiSelect"] label {
          color: #435B53 !important;
          font-weight: 650;
        }
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploaderDropzone"] {
          background: #F7FBF9 !important;
          border: 1.5px dashed #AFCFC2 !important;
          border-radius: 15px !important;
          padding: 1.2rem !important;
        }
        [data-testid="stFileUploader"] section:hover,
        [data-testid="stFileUploaderDropzone"]:hover {
          border-color: #147D73 !important;
          background: #F0F8F4 !important;
        }
        [data-testid="stFileUploader"] button,
        [data-testid="stFileUploaderDropzone"] button {
          background: #E5F2ED !important;
          border: 1px solid #CFE4DA !important;
          color: #0D655D !important;
          border-radius: 9px !important;
        }
        [data-testid="stFileUploader"] small,
        [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] {
          color: #687B73 !important;
        }
        [data-testid="stFileUploaderDropzoneInstructions"],
        [data-testid="stFileUploaderDropzoneInstructions"] div,
        [data-testid="stFileUploaderDropzoneInstructions"] span,
        [data-testid="stFileUploader"] label {
          color: #526A60 !important;
        }
        [data-testid="stExpander"] {
          border: 1px solid var(--dm-border);
          border-radius: 13px;
          background: #FFFFFF;
        }
        [data-testid="stChatMessage"] {
          border: 1px solid #E2EBE7;
          border-radius: 16px;
          background: #FFFFFF;
          padding: .9rem 1rem;
          margin-bottom: .65rem;
        }
        [data-testid="stChatInput"] {
          border: 1px solid #D8E5DF;
          border-radius: 17px;
          background: #FFFFFF;
          box-shadow: 0 8px 24px rgba(19, 66, 55, .08);
        }
        [data-testid="stChatInput"] textarea {
          color: #203F38 !important;
        }
        [data-testid="stProgressBar"] > div > div > div > div {
          background: #147D73 !important;
        }
        [data-testid="stAlert"] { border-radius: 12px; }

        @media (max-width: 900px) {
          [data-testid="stSidebar"] { min-width: 255px !important; max-width: 255px !important; }
          [data-testid="stMainBlockContainer"] { padding: 1.5rem 1.25rem 2.5rem; }
        }
        @media (max-width: 640px) {
          [data-testid="stMainBlockContainer"] { padding: 1.2rem .85rem 2rem; }
          .dm-hero { padding: 1.2rem; border-radius: 16px; }
          .dm-page-header { margin-bottom: 1rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def inject_workspace_styles() -> None:
    """Public style hook used by the login screen and workspace pages."""
    _inject_workspace_styles()


def _select_page(page: str) -> None:
    st.session_state["current_page"] = page


def render_sidebar(doc_count: int, chunk_count: int, llm_status: tuple[bool, str]) -> str:
    """Render compact navigation and high-contrast workspace status."""
    _inject_workspace_styles()
    current_page = st.session_state.get("current_page", "Dashboard")
    nav_lookup = {item[0]: (item[1], item[2]) for item in NAV_ITEMS}

    with st.sidebar:
        st.markdown(
            """
            <div class="dm-sidebar-brand">
              <div class="dm-sidebar-logo">📄</div>
              <div>
                <div class="dm-sidebar-name">DocuMind</div>
                <div class="dm-sidebar-sub">Document intelligence workspace</div>
              </div>
            </div>
            <div style="height:1.25rem"></div>
            """,
            unsafe_allow_html=True,
        )

        for page, icon, label in NAV_ITEMS:
            st.button(
                f"{icon}  {label}",
                key=f"nav_{page.lower().replace(' ', '_').replace('/', '_')}",
                type="primary" if current_page == page else "secondary",
                use_container_width=True,
                on_click=_select_page,
                args=(page,),
            )

        st.markdown(
            """
            <div class="dm-sidebar-divider"></div>
            <div class="dm-sidebar-label">WORKSPACE STATUS</div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="dm-sidebar-stats">
              <div class="dm-sidebar-stat">
                <div class="dm-sidebar-stat-label">Documents</div>
                <div class="dm-sidebar-stat-value">{int(doc_count)}</div>
              </div>
              <div class="dm-sidebar-stat">
                <div class="dm-sidebar-stat-label">Indexed chunks</div>
                <div class="dm-sidebar-stat-value">{int(chunk_count)}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        ok, msg = llm_status
        provider_text = escape(str(msg))
        dot_class = "ok" if ok else ""
        status_text = "AI provider ready" if ok else "AI provider needs setup"
        st.markdown(
            f"""
            <div class="dm-provider">
              <span class="dm-provider-dot {dot_class}"></span>
              <strong>{status_text}</strong><br>
              {provider_text}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
        if st.session_state.get("authenticated") and st.session_state.get("auth_enabled"):
            if st.button("↪  Sign out", key="dm_sign_out", use_container_width=True):
                st.session_state["authenticated"] = False
                st.rerun()

    return current_page
