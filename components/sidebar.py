from html import escape

import streamlit as st


NAV_ITEMS = [
    ("Dashboard", "▦", "Dashboard"),
    ("Upload Documents", "＋", "Upload documents"),
    ("Document Library", "▤", "Knowledge Base"),
    ("AI Chat Assistant", "✦", "AI Workspace"),
    ("Source References", "⌕", "Source Explorer"),
    ("Chat History", "◷", "Conversation History"),
    ("System Monitoring", "◫", "Analytics"),
    ("Settings / About", "⚙", "Settings"),
]


def _inject_workspace_styles() -> None:
    """Apply the DocuMind enterprise knowledge-base design system."""
    st.markdown(
        """
        <style>
        :root {
          --dm-bg: #F3F6FD;
          --dm-surface: #FFFFFF;
          --dm-surface-soft: #F8FAFF;
          --dm-blue: #2563EB;
          --dm-blue-dark: #174BB8;
          --dm-blue-soft: #EAF1FF;
          --dm-ink: #17243C;
          --dm-text: #4D5D75;
          --dm-muted: #7A879B;
          --dm-border: #E5EAF3;
          --dm-shadow: 0 7px 24px rgba(36, 66, 122, .055);
        }

        html, body, [class*="css"] {
          font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .stApp, [data-testid="stAppViewContainer"] {
          background: var(--dm-bg);
          color: var(--dm-ink);
        }
        [data-testid="stHeader"] { background: rgba(243, 246, 253, .96); }
        [data-testid="stMainBlockContainer"] {
          max-width: 1540px;
          padding: 1.15rem 1.55rem 2.8rem;
        }
        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }

        h1, h2, h3, h4 {
          color: var(--dm-ink) !important;
          letter-spacing: -.03em;
        }
        h1 { font-size: clamp(1.8rem, 2.55vw, 2.35rem) !important; font-weight: 780 !important; }
        h2 { font-weight: 760 !important; }
        p { color: var(--dm-text); }
        [data-testid="stCaptionContainer"] { color: var(--dm-muted); }

        .dm-eyebrow {
          color: #4779D5 !important;
          text-transform: uppercase;
          font-size: .69rem;
          font-weight: 850;
          letter-spacing: .13em;
          margin: 0 0 .45rem;
        }
        .dm-page-header { margin: .15rem 0 1.05rem; }
        .dm-page-header h1 { margin: 0 0 .3rem; }
        .dm-page-header p {
          color: #74829A !important;
          font-size: .9rem;
          line-height: 1.55;
          margin: 0;
        }
        .dm-subtitle { color: #74829A !important; font-size: .9rem; line-height: 1.55; }
        .dm-section-title {
          color: var(--dm-ink);
          font-size: .98rem;
          font-weight: 780;
          margin: .25rem 0 .65rem;
        }
        .dm-doc-title { color: var(--dm-ink); font-size: .87rem; font-weight: 720; overflow-wrap: anywhere; }
        .dm-muted { color: #7A879B !important; font-size: .75rem; line-height: 1.45; }
        .dm-pill {
          display: inline-flex;
          align-items: center;
          border-radius: 999px;
          padding: .25rem .55rem;
          background: #EAF1FF;
          color: #2459BE !important;
          font-size: .68rem;
          font-weight: 780;
        }
        .dm-type-pill {
          display: inline-block; border-radius: 6px; padding: .18rem .38rem;
          color: #315FAF; background: #EEF4FF; font-size: .66rem; font-weight: 760;
        }
        .dm-icon-tile {
          display: inline-flex; width: 36px; height: 36px;
          align-items: center; justify-content: center;
          background: #EDF3FF; color: #2E64C4;
          border-radius: 11px; font-size: 1.02rem; flex: 0 0 36px;
        }

        /* Sidebar inspired by the supplied enterprise knowledge-base reference. */
        [data-testid="stSidebar"] {
          background: #FFFFFF !important;
          border-right: 1px solid #E8EDF6;
          min-width: 268px !important;
          max-width: 268px !important;
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.05rem; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--dm-muted); }
        [data-testid="stSidebar"] [data-testid="stButton"] { margin: 0 0 .24rem; }
        [data-testid="stSidebar"] [data-testid="stButton"] button {
          width: 100%; min-height: 2.55rem;
          justify-content: flex-start !important; text-align: left !important;
          padding: .48rem .75rem; border-radius: 10px;
          border: 1px solid transparent; background: transparent;
          color: #48566D; font-size: .86rem; font-weight: 620; box-shadow: none;
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button:hover {
          background: #F4F7FF; border-color: #E7EDFA; color: #245EC8;
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
          background: #EAF1FF !important; border-color: #DFE9FF !important;
          color: #1F55B5 !important; font-weight: 790 !important;
        }
        .dm-sidebar-brand { display:flex; align-items:center; gap:10px; padding:.25rem .05rem .55rem; }
        .dm-sidebar-logo {
          display:grid; place-items:center; width:40px; height:40px; flex:0 0 40px;
          border-radius:13px; background:linear-gradient(145deg,#DDF0FF,#EAEAFF);
          color:#2464D5; font-size:21px; font-weight:850;
        }
        .dm-sidebar-name { color:#18263F; font-size:1.1rem; font-weight:850; line-height:1.05; letter-spacing:-.02em; }
        .dm-sidebar-sub { color:#8591A4; font-size:.66rem; margin-top:4px; }
        .dm-sidebar-divider { height:1px; background:#E8EDF5; margin:.8rem 0; }
        .dm-sidebar-label { color:#9AA5B5; font-size:.63rem; font-weight:850; letter-spacing:.12em; margin:.1rem 0 .55rem; }
        .dm-copilot-card {
          border:1px solid #E6ECF6; border-radius:14px; padding:.85rem .8rem;
          background:linear-gradient(145deg,#F8FAFF,#F1F5FF); margin-top:.9rem;
        }
        .dm-copilot-title { color:#1F3151; font-weight:780; font-size:.82rem; margin-bottom:.28rem; }
        .dm-copilot-copy { color:#78869B; font-size:.69rem; line-height:1.45; }
        .dm-user-footer {
          border-top:1px solid #EBEFF6; margin-top:1rem; padding:.85rem .1rem .1rem;
          display:flex; align-items:center; gap:9px;
        }
        .dm-user-avatar {
          width:34px; height:34px; border-radius:50%; background:#E4ECFB;
          display:grid; place-items:center; color:#315BA8; font-size:.72rem; font-weight:850;
        }
        .dm-user-name { color:#27364E; font-weight:750; font-size:.75rem; }
        .dm-user-role { color:#8995A8; font-size:.65rem; margin-top:2px; }

        /* Global top search/action strip. */
        .dm-topbar-spacer { height:.1rem; }
        [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] input {
          border:1px solid #E5EAF3 !important; border-radius:11px !important;
          background:#FFFFFF !important; color:#233550 !important;
          min-height:2.55rem;
        }
        [data-testid="stTextInput"] input::placeholder { color:#9AA5B5 !important; }
        [data-testid="stTextInput"] label,
        [data-testid="stSelectbox"] label,
        [data-testid="stMultiSelect"] label,
        [data-testid="stTextArea"] label { color:#56657C !important; font-weight:650; }
        .stButton > button, .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] button {
          min-height:2.45rem; border-radius:10px;
          border:1px solid #E0E7F2; color:#40536F; font-weight:700; background:#FFFFFF;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
          border-color:#B6CBF5; color:#1F5BC6; background:#F7F9FF;
        }
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] button[kind="primary"] {
          background:#2563EB !important; border-color:#2563EB !important; color:#FFFFFF !important;
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
          background:#174BB8 !important; border-color:#174BB8 !important;
        }
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] div[data-baseweb="select"] > div,
        [data-testid="stTextArea"] textarea {
          border-radius:10px !important; border-color:#E0E7F2 !important;
          background:#FFFFFF !important; color:#243650 !important;
        }

        /* White cards, KPI tiles and table surfaces. */
        [data-testid="stVerticalBlockBorderWrapper"] {
          background:#FFFFFF; border:1px solid #E7ECF4 !important;
          border-radius:15px !important; box-shadow:0 3px 13px rgba(38,64,110,.035);
        }
        [data-testid="stMetric"] {
          background:#FFFFFF; border:1px solid #E7ECF4; border-radius:14px;
          padding:.88rem .95rem; box-shadow:0 4px 16px rgba(35,65,120,.035);
        }
        [data-testid="stMetricLabel"] { color:#7B879A !important; font-size:.73rem !important; }
        [data-testid="stMetricValue"] { color:#1B2B47 !important; font-weight:820; font-size:1.6rem !important; }
        [data-testid="stMetricDelta"] { font-size:.68rem !important; }
        [data-testid="stFileUploader"] section,
        [data-testid="stFileUploaderDropzone"] {
          background:#F8FAFF !important; border:1.5px dashed #B9C9E6 !important;
          border-radius:14px !important; padding:1.15rem !important;
        }
        [data-testid="stFileUploader"] section:hover,
        [data-testid="stFileUploaderDropzone"]:hover {
          border-color:#6090E8 !important; background:#F2F6FF !important;
        }
        [data-testid="stFileUploader"] button,
        [data-testid="stFileUploaderDropzone"] button {
          background:#EDF3FF !important; border:1px solid #D9E5FF !important;
          color:#2159BC !important; border-radius:9px !important;
        }
        [data-testid="stFileUploader"] small,
        [data-testid="stFileUploader"] label,
        [data-testid="stFileUploaderDropzoneInstructions"],
        [data-testid="stFileUploaderDropzoneInstructions"] div,
        [data-testid="stFileUploaderDropzoneInstructions"] span {
          color:#60718C !important;
        }
        [data-testid="stExpander"] { border:1px solid #E5EAF3; border-radius:12px; background:#FFFFFF; }
        [data-testid="stTabs"] [role="tablist"] { border-bottom:1px solid #E9EEF6; gap:1rem; }
        [data-testid="stTabs"] button[role="tab"] { color:#71809A !important; font-size:.78rem; font-weight:650; padding:.6rem .45rem; }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color:#245FC9 !important; border-bottom:2px solid #2B6DE1 !important; }
        [data-testid="stChatMessage"] {
          border:1px solid #E5EAF3; border-radius:15px; background:#FFFFFF;
          padding:.85rem 1rem; margin-bottom:.6rem;
        }
        [data-testid="stChatInput"] {
          border:1px solid #DCE5F4; border-radius:15px; background:#FFFFFF;
          box-shadow:0 7px 20px rgba(30,65,130,.07);
        }
        [data-testid="stChatInput"] textarea { color:#243650 !important; }
        [data-testid="stProgressBar"] > div > div > div > div { background:#3977E5 !important; }
        [data-testid="stAlert"] { border-radius:11px; }
        .dm-table-rule { height:1px; background:#EEF1F7; margin:.15rem 0; }
        .dm-table-cell { color:#52627A; font-size:.76rem; padding-top:.75rem; white-space:nowrap; }
        .dm-file-icon {
          width:31px; height:31px; flex:0 0 31px; display:grid; place-items:center;
          border-radius:9px; background:#F0F4FC; font-size:.95rem;
        }
        .dm-status-good { color:#23976C; font-size:.68rem; font-weight:760; white-space:nowrap; }
        .dm-status-pending { color:#C58A2C; font-size:.68rem; font-weight:760; white-space:nowrap; }
        .dm-health-ring-wrap { display:flex; align-items:center; justify-content:center; gap:12px; padding:.35rem 0 .2rem; }
        .dm-health-ring {
          width:92px; height:92px; flex:0 0 92px; border-radius:50%;
          background:conic-gradient(#42BE89 0deg var(--health), #EAF0F8 var(--health) 360deg);
          display:grid; place-items:center; position:relative;
        }
        .dm-health-ring:before { content:""; position:absolute; inset:8px; border-radius:50%; background:#FFFFFF; }
        .dm-health-ring > div { position:relative; z-index:1; display:flex; flex-direction:column; align-items:center; }
        .dm-health-ring strong { color:#1F2F4B; font-size:1.12rem; line-height:1.1; }
        .dm-health-ring span { color:#8995A7; font-size:.57rem; margin-top:2px; }
        .dm-health-legend { display:grid; gap:8px; min-width:0; }
        .dm-health-legend div { display:grid; grid-template-columns:8px 1fr auto; align-items:center; gap:6px; font-size:.64rem; color:#78869A; white-space:nowrap; }
        .dm-health-legend b { color:#40516B; font-weight:760; }
        .dm-health-legend i { width:7px; height:7px; border-radius:50%; display:block; }
        .dm-dot-green { background:#42BE89; } .dm-dot-amber { background:#E3AC52; }
        .dm-recent-item { display:flex; gap:9px; align-items:center; padding:.48rem 0; border-bottom:1px solid #F0F2F7; }
        .dm-recent-item:last-child { border-bottom:0; }
        .dm-activity-item { display:flex; align-items:flex-start; gap:9px; padding:.45rem 0; }
        .dm-activity-dot { width:8px; height:8px; flex:0 0 8px; margin-top:5px; border-radius:50%; background:#47BE8D; }
        .dm-activity-blue { background:#4787EA; } .dm-activity-violet { background:#9472E7; }
        .dm-provider {
          margin-top:.65rem; padding:.6rem .65rem; border-radius:11px;
          background:#F7F9FD; border:1px solid #E8EDF5; color:#61718A;
          font-size:.68rem; line-height:1.4;
        }
        .dm-provider strong { color:#354864; }
        .dm-provider-dot { display:inline-block; width:7px; height:7px; border-radius:50%; margin-right:6px; background:#D6A24A; }
        .dm-provider-dot.ok { background:#32AC7E; }

        @media (max-width: 1050px) {
          [data-testid="stSidebar"] { min-width:245px !important; max-width:245px !important; }
          [data-testid="stMainBlockContainer"] { padding:1rem 1.1rem 2.2rem; }
        }
        @media (max-width: 700px) {
          [data-testid="stSidebar"] { min-width:0 !important; max-width:unset !important; }
          [data-testid="stMainBlockContainer"] { padding:.85rem .7rem 1.8rem; }
          .dm-page-header { margin-bottom:.85rem; }
        }
        
        /* NEXORA-inspired dashboard refinement */
        .dm-page-header { margin:.25rem 0 1.15rem; }
        .dm-page-header h1 { font-size:1.55rem !important; font-weight:760 !important; letter-spacing:-.035em; }
        .dm-page-header p { font-size:.78rem !important; color:#8793A6 !important; }
        [data-testid="stMetric"] { min-height:122px; padding:.8rem .85rem !important; border-radius:13px !important; background:linear-gradient(145deg,#FFFFFF,#FBFCFF) !important; }
        [data-testid="stMetricLabel"] { font-size:.68rem !important; color:#78869B !important; }
        [data-testid="stMetricValue"] { font-size:1.45rem !important; color:#17243C !important; }
        [data-testid="stMetricDelta"] { font-size:.62rem !important; }
        .dm-section-title { font-size:.82rem !important; font-weight:760 !important; }
        .dm-doc-title { font-size:.73rem !important; font-weight:680 !important; }
        .dm-muted { font-size:.65rem !important; }
        .dm-table-cell { font-size:.68rem !important; }
        .dm-type-pill { font-size:.59rem !important; }
        [data-testid="stVerticalBlockBorderWrapper"] { border-radius:13px !important; box-shadow:0 4px 18px rgba(37,69,125,.045) !important; }
        [data-testid="stTabs"] button[role="tab"] { font-size:.7rem !important; }
        @media(max-width:900px) {
          [data-testid="stMainBlockContainer"] { padding:.8rem .8rem 2rem !important; }
          [data-testid="stSidebar"] { min-width:220px !important; max-width:220px !important; }
        }


        /* Modern Enterprise design system — shared by every workspace page. */
        :root {
          --dm-bg:#F5F8FE; --dm-surface:#FFFFFF; --dm-blue:#245FE5;
          --dm-blue-dark:#1749B5; --dm-blue-soft:#EAF1FF;
          --dm-ink:#17243B; --dm-text:#52627A; --dm-muted:#8491A5;
          --dm-border:#E4EAF4; --dm-shadow:0 8px 26px rgba(35,65,120,.055);
        }
        .stApp,[data-testid="stAppViewContainer"] {background:#F5F8FE!important;}
        [data-testid="stHeader"] {background:rgba(245,248,254,.94)!important;}
        [data-testid="stMainBlockContainer"] {max-width:1600px;padding:1.25rem 1.8rem 3rem!important;}
        [data-testid="stSidebar"] {background:#fff!important;border-right:1px solid #E5EBF4!important;min-width:252px!important;max-width:252px!important;}
        [data-testid="stSidebar"] > div:first-child {padding:1.15rem .9rem 1rem!important;}
        .dm-sidebar-brand {padding:.35rem .45rem 1.1rem!important;gap:12px!important;}
        .dm-sidebar-logo {width:42px;height:42px;border-radius:13px;background:linear-gradient(145deg,#E5F0FF,#DCE7FF)!important;color:#245FE5!important;box-shadow:inset 0 0 0 1px #D7E5FF;}
        .dm-sidebar-name {font-size:1.12rem!important;letter-spacing:-.035em!important;color:#182944!important;}
        .dm-sidebar-sub {font-size:.64rem!important;color:#8A97AA!important;}
        [data-testid="stSidebar"] [data-testid="stButton"] button {min-height:2.65rem!important;border-radius:9px!important;padding:.52rem .78rem!important;font-size:.82rem!important;font-weight:620!important;color:#59677D!important;}
        [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {background:#EAF1FF!important;border:1px solid #DCE8FF!important;color:#2058C4!important;box-shadow:inset 3px 0 #3475E8!important;}
        .dm-copilot-card {background:linear-gradient(135deg,#F5F8FF,#EDF3FF)!important;border:1px solid #DFE8F8!important;border-radius:13px!important;padding:1rem!important;}
        .dm-user-footer {padding:.9rem .3rem!important;}
        .dm-page-header {margin:.2rem 0 1.25rem!important;}
        .dm-page-header h1 {font-size:1.72rem!important;font-weight:780!important;letter-spacing:-.045em!important;color:#192A45!important;}
        .dm-page-header p {font-size:.82rem!important;color:#8491A5!important;}
        [data-testid="stMetric"] {border:1px solid #E5EBF4!important;border-radius:14px!important;background:#fff!important;box-shadow:0 4px 16px rgba(35,65,120,.035)!important;padding:1rem!important;min-height:116px;}
        [data-testid="stMetricLabel"] {color:#7D8BA0!important;font-size:.72rem!important;font-weight:650!important;}
        [data-testid="stMetricValue"] {color:#192A45!important;font-size:1.65rem!important;font-weight:790!important;letter-spacing:-.035em!important;}
        [data-testid="stVerticalBlockBorderWrapper"] {border:1px solid #E5EBF4!important;border-radius:14px!important;background:#fff!important;box-shadow:0 5px 18px rgba(35,65,120,.035)!important;}
        .dm-section-title {font-size:.88rem!important;font-weight:760!important;color:#22334E!important;}
        .dm-doc-title {font-size:.76rem!important;color:#263751!important;font-weight:680!important;}
        .dm-muted {font-size:.68rem!important;color:#8794A7!important;}
        .dm-table-rule {background:#EDF1F7!important;margin:.28rem 0!important;}
        .dm-file-icon {background:#EDF3FF!important;border:1px solid #E3EBFA!important;}
        [data-testid="stTabs"] button[role="tab"] {font-size:.74rem!important;font-weight:650!important;}
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {color:#245FE5!important;border-bottom:2px solid #245FE5!important;}
        .stButton>button,[data-testid="stFormSubmitButton"] button {border-radius:9px!important;font-weight:680!important;min-height:2.5rem!important;}
        .stButton>button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"] {background:#245FE5!important;border-color:#245FE5!important;color:#fff!important;box-shadow:0 4px 10px rgba(36,95,229,.14)!important;}
        [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"] div[data-baseweb="select"]>div {border:1px solid #DFE6F0!important;border-radius:9px!important;background:#fff!important;}
        [data-testid="stChatMessage"] {border:1px solid #E5EBF4!important;border-radius:13px!important;background:#fff!important;}
        [data-testid="stChatInput"] {border:1px solid #DDE6F3!important;border-radius:13px!important;background:#fff!important;}
        @media(max-width:850px){[data-testid="stMainBlockContainer"]{padding:.9rem .8rem 2rem!important;}[data-testid="stSidebar"]{min-width:0!important;max-width:unset!important;}}

        
        /* FINAL DOCUMIND DESIGN OVERRIDES */
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
        html,body,[class*="css"]{font-family:'DM Sans',Inter,system-ui,sans-serif!important}
        .stApp,[data-testid="stAppViewContainer"]{background:#F6F8FC!important;color:#17243B!important}
        [data-testid="stHeader"]{background:rgba(246,248,252,.96)!important}
        [data-testid="stMainBlockContainer"]{max-width:1600px!important;padding:1.05rem 1.65rem 2.5rem!important}
        [data-testid="stSidebar"]{background:#fff!important;border-right:1px solid #E7EBF2!important;min-width:252px!important;max-width:252px!important}
        [data-testid="stSidebar"] [data-testid="stButton"] button{min-height:2.55rem!important;border-radius:9px!important;background:transparent!important;border:1px solid transparent!important;color:#59677C!important;font-size:.8rem!important;font-weight:650!important;text-align:left!important;justify-content:flex-start!important;padding:.48rem .72rem!important;box-shadow:none!important}
        [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{background:#EDF3FF!important;border-color:#E1EAFC!important;color:#2057BD!important;box-shadow:inset 3px 0 #3473E4!important}
        .dm-sidebar-logo{background:#EAF1FF!important;color:#2864DC!important;border-radius:12px!important}
        .dm-sidebar-name{color:#17243B!important}.dm-sidebar-sub{color:#8995A7!important}
        .dm-page-header{margin:.1rem 0 1.15rem!important}
        .dm-page-header h1{font-size:1.65rem!important;font-weight:800!important;color:#17243B!important;letter-spacing:-.04em!important;margin:0 0 .25rem!important}
        .dm-page-header p{font-size:.82rem!important;color:#7D899C!important;margin:0!important}
        [data-testid="stMetric"]{background:#fff!important;border:1px solid #E5EAF2!important;border-radius:12px!important;padding:.9rem!important;min-height:104px;box-shadow:0 5px 18px rgba(28,50,92,.045)!important}
        [data-testid="stMetricLabel"]{font-size:.69rem!important;color:#78869A!important;font-weight:650!important}
        [data-testid="stMetricValue"]{font-size:1.55rem!important;color:#1A2A45!important;font-weight:800!important}
        [data-testid="stVerticalBlockBorderWrapper"]{background:#fff!important;border:1px solid #E5EAF2!important;border-radius:13px!important;box-shadow:0 5px 18px rgba(28,50,92,.045)!important}
        .stButton>button,[data-testid="stFormSubmitButton"] button{border-radius:9px!important;font-weight:700!important}
        .stButton>button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#2864DC!important;border-color:#2864DC!important;color:#fff!important}
        .stButton>button[kind="primary"] p,[data-testid="stFormSubmitButton"] button[kind="primary"] p{color:#fff!important}
        [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{border:1px solid #DFE6F0!important;border-radius:9px!important;background:#fff!important}
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:#2864DC!important;border-bottom:2px solid #2864DC!important}
        @media(max-width:700px){[data-testid="stMainBlockContainer"]{padding:.8rem .65rem 1.8rem!important}}

        </style>
        """,
        unsafe_allow_html=True,
    )


def inject_workspace_styles() -> None:
    """Public style hook used by the login screen and workspace pages."""
    _inject_workspace_styles()


def _select_page(page: str) -> None:
    st.session_state["current_page"] = page


def _go_upload() -> None:
    st.session_state["current_page"] = "Upload Documents"


def _go_chat() -> None:
    st.session_state["current_page"] = "AI Chat Assistant"


def render_topbar() -> None:
    """Render the shared search and primary action row."""
    _inject_workspace_styles()
    search_col, spacer_col, action_col = st.columns([4.5, 1.8, 1.35], vertical_alignment="center")
    with search_col:
        st.text_input(
            "Search documents, folders, tags…",
            key="global_search",
            placeholder="⌕  Search documents, folders, tags…",
            label_visibility="collapsed",
        )
    with spacer_col:
        st.markdown("<div class='dm-topbar-spacer'></div>", unsafe_allow_html=True)
    with action_col:
        st.button(
            "＋  Add document",
            key="dm_top_add_document",
            type="primary",
            use_container_width=True,
            on_click=_go_upload,
        )


def render_sidebar(doc_count: int, chunk_count: int, llm_status: tuple[bool, str]) -> str:
    """Render document-first navigation and the AI copilot shortcut."""
    _inject_workspace_styles()
    current_page = st.session_state.get("current_page", "Dashboard")

    with st.sidebar:
        st.markdown(
            """
            <div class="dm-sidebar-brand">
              <div class="dm-sidebar-logo">✦</div>
              <div>
                <div class="dm-sidebar-name">DocuMind</div>
                <div class="dm-sidebar-sub">Document intelligence workspace</div>
              </div>
            </div>
            <div style="height:1.2rem"></div>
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

        ok, msg = llm_status
        provider_text = escape(str(msg))
        dot_class = "ok" if ok else ""
        status_label = "AI provider connected" if ok else "AI provider setup required"
        st.markdown(
            f"""
            <div class="dm-copilot-card">
              <div class="dm-copilot-title">✦  AI Copilot</div>
              <div class="dm-copilot-copy">Ask, analyze, and retrieve information from your indexed documents.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Copilot  →", key="dm_sidebar_copilot", use_container_width=True, on_click=_go_chat):
            pass

        st.markdown(
            f"""
            <div class="dm-sidebar-divider"></div>
            <div class="dm-provider">
              <span class="dm-provider-dot {dot_class}"></span>
              <strong>{status_label}</strong><br>
              {provider_text}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="dm-user-footer">
              <div class="dm-user-avatar">AD</div>
              <div><div class="dm-user-name">Workspace Admin</div><div class="dm-user-role">Administrator</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.get("authenticated") and st.session_state.get("auth_enabled"):
            if st.button("Sign out", key="dm_sign_out", use_container_width=True):
                st.session_state["authenticated"] = False
                st.rerun()

    return st.session_state.get("current_page", current_page)
