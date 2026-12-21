import html
from typing import Dict, List, Optional, Tuple
import streamlit as st

from components.icons import lucide_data_uri, lucide_svg


def _build_sidebar_icon_css() -> str:
    """Generate CSS ::before Lucide mask rules for the 8 sidebar nav buttons."""
    icon_names = [
        "layout-grid",
        "folder-lock",
        "upload",
        "sparkles",
        "file-search",
        "history",
        "bar-chart",
        "settings",
    ]
    rules = []
    for idx, icon_name in enumerate(icon_names):
        uri = lucide_data_uri(icon_name)
        rules.append(
            f"""
div.st-key-nav_{idx} button p::before {{
    -webkit-mask-image: {uri};
    mask-image: {uri};
}}"""
        )
    return "\n".join(rules)


GLOBAL_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {{
    --dm-bg: #F4F7FC;
    --dm-surface: #FFFFFF;
    --dm-border: #E8EEF6;
    --dm-border-strong: #DCE5F2;
    --dm-text: #0F172A;
    --dm-muted: #64748B;
    --dm-subtle: #94A3B8;
    --dm-blue: #2563EB;
    --dm-blue-hover: #1D4ED8;
    --dm-blue-light: #EFF6FF;
    --dm-blue-soft: #DBEAFE;
    --dm-green: #22C55E;
    --dm-amber: #F59E0B;
    --dm-red: #EF4444;
    --dm-shadow: 0 4px 20px rgba(15, 23, 42, 0.035);
}}

*, *::before, *::after {{
    box-sizing: border-box;
}}

html, body, [class*="css"], .stApp {{
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    color: var(--dm-text);
}}

html, body, .stApp, [data-testid="stAppViewContainer"] {{
    background: var(--dm-bg) !important;
    overflow-x: hidden !important;
    max-width: 100vw !important;
}}

/* Remove Deploy button / MainMenu / Footer & keep header + sidebar toggle accessible */
#MainMenu, footer,
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"],
[data-testid="stDecoration"] {{
    display: none !important;
}}

header[data-testid="stHeader"] {{
    background: transparent !important;
    pointer-events: none !important;
    height: 2.6rem !important;
}}

[data-testid="stToolbar"] {{
    background: transparent !important;
    pointer-events: none !important;
}}

[data-testid="collapsedControl"],
button[data-testid="stExpandSidebarButton"],
button[data-testid="stSidebarCollapseButton"] {{
    pointer-events: auto !important;
    background: #FFFFFF !important;
    border: 1px solid var(--dm-border) !important;
    border-radius: 10px !important;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08) !important;
    color: #334155 !important;
}}

/* Main container spacing */
.block-container,
div[data-testid="stMainBlockContainer"] {{
    padding-top: 1.15rem !important;
    padding-bottom: 2.25rem !important;
    padding-left: 1.75rem !important;
    padding-right: 1.75rem !important;
    max-width: 1480px !important;
}}

/* Centered login card scope */
div[data-testid="stMainBlockContainer"]:has(.dm-login-card-header) {{
    max-width: 460px !important;
    margin: 2.75rem auto 0 auto !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}}

@media (max-width: 992px) {{
    .block-container,
    div[data-testid="stMainBlockContainer"] {{
        padding-top: 2.9rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}
    div[data-testid="stMainBlockContainer"]:has(.dm-login-card-header) {{
        padding-top: 1.25rem !important;
        margin-top: 1rem !important;
    }}
}}

/* Sidebar styling */
section[data-testid="stSidebar"] {{
    background: #FFFFFF !important;
    border-right: 1px solid var(--dm-border) !important;
    box-shadow: 4px 0 24px rgba(15, 23, 42, 0.025) !important;
}}

section[data-testid="stSidebar"] > div:first-child {{
    padding-top: 1rem !important;
    padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;
}}

/* Primary Buttons (Royal Blue) */
button[kind="primary"],
div.stButton > button[data-testid="stBaseButton-primary"],
div.stButton > button[data-testid="baseButton-primary"],
div[data-testid="stFormSubmitButton"] > button {{
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: 1px solid #2563EB !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    padding: 0.48rem 1rem !important;
    box-shadow: 0 3px 12px rgba(37, 99, 235, 0.24) !important;
    transition: background 0.14s ease, transform 0.14s ease, box-shadow 0.14s ease !important;
    white-space: nowrap !important;
}}

button[kind="primary"]:hover,
div.stButton > button[data-testid="stBaseButton-primary"]:hover,
div.stButton > button[data-testid="baseButton-primary"]:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
    background: #1D4ED8 !important;
    border-color: #1D4ED8 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 5px 16px rgba(37, 99, 235, 0.32) !important;
}}

/* Secondary & Popover Buttons */
button[kind="secondary"],
div.stButton > button[data-testid="stBaseButton-secondary"],
div.stButton > button[data-testid="baseButton-secondary"],
div[data-testid="stPopover"] > button {{
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid var(--dm-border-strong) !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
    font-size: 0.84rem !important;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03) !important;
    transition: all 0.14s ease !important;
}}

button[kind="secondary"]:hover,
div.stButton > button[data-testid="stBaseButton-secondary"]:hover,
div.stButton > button[data-testid="baseButton-secondary"]:hover,
div[data-testid="stPopover"] > button:hover {{
    background: #F8FAFC !important;
    border-color: #CBD5E1 !important;
    color: #2563EB !important;
}}

/* Sidebar Nav Button Menu (dm_sidebar_nav) - placed AFTER global buttons for exact specificity */
section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav {{
    gap: 0.18rem !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button {{
    width: 100% !important;
    justify-content: flex-start !important;
    text-align: left !important;
    padding: 0.52rem 0.8rem !important;
    border-radius: 11px !important;
    box-shadow: none !important;
    transform: none !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[kind="secondary"],
section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[data-testid="stBaseButton-secondary"] {{
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #475569 !important;
    font-weight: 500 !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[kind="secondary"]:hover,
section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[data-testid="stBaseButton-secondary"]:hover {{
    background: #F8FAFC !important;
    border-color: #F1F5F9 !important;
    color: #0F172A !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[kind="primary"],
section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[data-testid="stBaseButton-primary"] {{
    background: #EFF6FF !important;
    border: 1px solid #DBEAFE !important;
    color: #2563EB !important;
    font-weight: 600 !important;
    box-shadow: 0 2px 8px rgba(37, 99, 235, 0.08) !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[kind="primary"]:hover,
section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button[data-testid="stBaseButton-primary"]:hover {{
    background: #E0ECFF !important;
    border-color: #BFDBFE !important;
    color: #1D4ED8 !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button p {{
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    gap: 0.65rem !important;
    margin: 0 !important;
    font-size: 0.875rem !important;
    line-height: 1.3 !important;
    color: inherit !important;
}}

section[data-testid="stSidebar"] div.st-key-dm_sidebar_nav div.stButton > button p::before {{
    content: "";
    width: 17px;
    height: 17px;
    display: inline-block;
    flex-shrink: 0;
    background-color: currentColor;
    -webkit-mask-size: contain;
    mask-size: contain;
    -webkit-mask-repeat: no-repeat;
    mask-repeat: no-repeat;
    -webkit-mask-position: center;
    mask-position: center;
}}

{_build_sidebar_icon_css()}

/* Clean light styling on Password visibility eye toggle */
div[data-testid="stTextInput"] button {{
    background: transparent !important;
    color: #64748B !important;
    border: none !important;
    box-shadow: none !important;
}}
div[data-testid="stTextInput"] button:hover {{
    color: #2563EB !important;
    background: #F1F5F9 !important;
}}

/* Inputs & Selectboxes */
div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div,
div[data-testid="stTextArea"] textarea {{
    background: #FFFFFF !important;
    border: 1px solid var(--dm-border-strong) !important;
    border-radius: 11px !important;
    color: var(--dm-text) !important;
    font-size: 0.88rem !important;
}}

div[data-testid="stTextInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus {{
    border-color: #2563EB !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
}}

/* Tabs styling */
button[data-baseweb="tab"] {{
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    color: #64748B !important;
    padding-bottom: 0.6rem !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color: #2563EB !important;
}}

div[data-baseweb="tab-highlight"] {{
    background-color: #2563EB !important;
}}

/* Metrics */
div[data-testid="stMetric"] {{
    background: #FFFFFF;
    border: 1px solid var(--dm-border);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    box-shadow: var(--dm-shadow);
}}

div[data-testid="stMetricLabel"] {{
    color: #64748B !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}}

div[data-testid="stMetricValue"] {{
    color: #0F172A !important;
    font-weight: 700 !important;
}}

/* Expander & Chat messages */
details[data-testid="stExpander"] {{
    background: #FFFFFF !important;
    border: 1px solid var(--dm-border) !important;
    border-radius: 13px !important;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.025) !important;
}}

div[data-testid="stChatMessage"] {{
    background: #FFFFFF !important;
    border: 1px solid var(--dm-border) !important;
    border-radius: 15px !important;
    padding: 0.9rem 1.1rem !important;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.025) !important;
}}

/* Custom Card & Grid Utility Classes */
.dm-card {{
    background: #FFFFFF;
    border: 1px solid #E8EEF6;
    border-radius: 16px;
    padding: 1.05rem 1.15rem;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.035);
}}

.dm-page-title {{
    font-size: 1.48rem;
    font-weight: 700;
    color: #0F172A;
    letter-spacing: -0.02em;
    margin: 0;
    line-height: 1.25;
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    flex-wrap: nowrap;
}}

/* Enterprise Card containers */
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF !important;
    border: 1px solid var(--dm-border) !important;
    border-radius: 16px !important;
    box-shadow: var(--dm-shadow) !important;
    padding: 0.35rem !important;
}}

.dm-page-sub {{
    font-size: 0.88rem;
    color: #64748B;
    margin: 0.22rem 0 0 0;
}}

.dm-kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.85rem;
}}

@media (max-width: 1180px) {{
    .dm-kpi-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}

@media (max-width: 520px) {{
    .dm-kpi-grid {{
        grid-template-columns: 1fr;
    }}
}}

/* Stack Dashboard main/rail columns on tablet (<= 1024px) & wrap topbar/filterbar */
@media (max-width: 1024px) {{
    div[data-testid="stHorizontalBlock"]:has(.dm-kpi-grid),
    div[data-testid="stHorizontalBlock"]:has(.dm-table-section) {{
        flex-direction: column !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.dm-kpi-grid) > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.dm-table-section) > div[data-testid="stColumn"] {{
        width: 100% !important;
        flex: 1 1 100% !important;
        max-width: 100% !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.dm-topbar-marker),
    div[data-testid="stHorizontalBlock"]:has(.dm-filterbar-marker) {{
        flex-wrap: wrap !important;
        gap: 0.45rem !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.dm-topbar-marker) > div[data-testid="stColumn"] {{
        min-width: 110px !important;
    }}
    div[data-testid="stHorizontalBlock"]:has(.dm-filterbar-marker) > div[data-testid="stColumn"] {{
        min-width: 140px !important;
        flex: 1 1 45% !important;
    }}
}}

.dm-kpi-card {{
    background: #FFFFFF;
    border: 1px solid #E8EEF6;
    border-radius: 16px;
    padding: 0.95rem 1rem 0.7rem 1rem;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.035);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 142px;
}}

.dm-kpi-head {{
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.5rem;
}}

.dm-kpi-icon {{
    width: 28px;
    height: 28px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}

.dm-kpi-label {{
    font-size: 0.78rem;
    font-weight: 600;
    color: #475569;
    line-height: 1.2;
}}

.dm-kpi-val {{
    font-size: 1.7rem;
    font-weight: 700;
    color: #0F172A;
    letter-spacing: -0.025em;
    line-height: 1.12;
}}

.dm-kpi-sub {{
    font-size: 0.75rem;
    font-weight: 500;
    color: #64748B;
    margin-top: 0.32rem;
    margin-bottom: 0.35rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.dm-table-header {{
    display: grid;
    grid-template-columns: 2.5fr 0.7fr 0.95fr 1.1fr 1.05fr 0.95fr;
    gap: 0.5rem;
    padding: 0.55rem 0.6rem;
    border-bottom: 1px solid #EEF2F7;
    font-size: 0.76rem;
    font-weight: 600;
    color: #64748B;
}}

@media (max-width: 768px) {{
    .dm-table-header {{
        display: none;
    }}
}}

.dm-file-row {{
    display: flex;
    align-items: center;
    gap: 0.65rem;
    min-width: 0;
}}

.dm-file-icon {{
    width: 34px;
    height: 34px;
    border-radius: 10px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.68rem;
    font-weight: 700;
    flex-shrink: 0;
    letter-spacing: 0.02em;
}}

.dm-type-pill {{
    display: inline-block;
    padding: 0.16rem 0.52rem;
    border-radius: 7px;
    font-size: 0.71rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}}

.dm-status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.8rem;
    font-weight: 600;
    color: #1E293B;
}}

.dm-dot {{
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    flex-shrink: 0;
}}

.dm-rail-item {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.6rem;
    padding: 0.52rem 0;
    border-bottom: 1px solid #F1F5F9;
}}

.dm-rail-item:last-child {{
    border-bottom: none;
    padding-bottom: 0;
}}

/* Login shell */
.dm-login-card-header {{
    text-align: center;
    padding: 0.35rem 0 0.85rem 0;
}}

.dm-login-title {{
    font-size: 1.45rem;
    font-weight: 700;
    color: #0F172A;
    letter-spacing: -0.02em;
    margin: 0;
    text-align: center;
}}

.dm-login-tagline {{
    text-align: center;
    font-size: 0.82rem;
    color: #64748B;
    margin-top: 1rem;
}}

/* Accessibility and readable-content pass: enforce contrast on every page. */
html, body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stMain"], [data-testid="stMainBlockContainer"] {
    color: #17243B !important;
}
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
[data-testid="stCaptionContainer"], [data-testid="stText"],
[data-testid="stAlert"] p, [data-testid="stExpander"] summary,
[data-testid="stMetricLabel"], [data-testid="stMetricValue"],
label, .dm-page-title, .dm-page-sub, .dm-login-title,
.dm-login-tagline {
    color: #26364D !important;
}
.stMarkdown p, .stMarkdown li {
    line-height: 1.6 !important;
}
.stCaption, [data-testid="stCaptionContainer"] {
    color: #586A82 !important;
    opacity: 1 !important;
}
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input {
    color: #17243B !important;
    -webkit-text-fill-color: #17243B !important;
    caret-color: #1D4ED8 !important;
    background: #FFFFFF !important;
    opacity: 1 !important;
}
div[data-testid="stTextInput"] input::placeholder,
div[data-testid="stTextArea"] textarea::placeholder {
    color: #718096 !important;
    -webkit-text-fill-color: #718096 !important;
    opacity: 1 !important;
}
div[data-testid="stTextInput"] input:-webkit-autofill,
div[data-testid="stTextInput"] input:-webkit-autofill:hover,
div[data-testid="stTextInput"] input:-webkit-autofill:focus {
    -webkit-text-fill-color: #17243B !important;
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
}
div[data-testid="stTextInput"] button {
    color: #52647D !important;
    opacity: 1 !important;
}
div[data-testid="stTextInput"] button svg {
    stroke: #52647D !important;
}
[data-testid="stFileUploader"], [data-testid="stFileUploader"] *,
[data-testid="stAlert"], [data-testid="stAlert"] * {
    color: #26364D !important;
}
[data-testid="stFileUploaderDropzone"] {
    background: #F8FAFF !important;
    border: 1px dashed #9AAEC9 !important;
}
[data-testid="stFileUploaderDropzone"] button {
    color: #FFFFFF !important;
    background: #245FE5 !important;
    border: 1px solid #245FE5 !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #DCE5F0 !important;
}
.dm-empty-state, .dm-empty-state * {
    color: #33465F !important;
}
.dm-empty-state h1, .dm-empty-state h2, .dm-empty-state h3,
.dm-empty-state strong {
    color: #172B49 !important;
}
.dm-status-text, .dm-status-text * {
    color: #33465F !important;
}
[data-testid="stForm"] label,
[data-testid="stWidgetLabel"] p {
    color: #34465E !important;
    font-weight: 600 !important;
}
@media (prefers-contrast: more) {
    :root { --dm-muted: #40516A; --dm-subtle: #52647D; }
}


/* Final contrast override: typed values and tinted empty-state banners. */
.stApp input,
.stApp textarea,
.stApp [data-baseweb="input"] input,
.stApp [data-baseweb="textarea"] textarea,
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stTextArea"] textarea {
    color: #17243B !important;
    -webkit-text-fill-color: #17243B !important;
    opacity: 1 !important;
    caret-color: #1D4ED8 !important;
    background-color: #FFFFFF !important;
}
.stApp input::placeholder,
.stApp textarea::placeholder,
.stApp [data-baseweb="input"] input::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
    opacity: 1 !important;
}
/* Keep password masked by default; its entered characters remain high-contrast. */
.stApp input[type="password"] {
    color: #17243B !important;
    -webkit-text-fill-color: #17243B !important;
    letter-spacing: 0.12em;
}
/* Empty-state / status banners: dark text on pale backgrounds, never green-on-green. */
.stApp [data-testid="stAlert"],
.stApp [data-testid="stAlert"] > div,
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] span,
.stApp [data-testid="stAlert"] strong,
.stApp [data-testid="stAlert"] li {
    color: #17324D !important;
    opacity: 1 !important;
}
.stApp [data-testid="stAlert"][kind="success"],
.stApp [data-testid="stAlert"][kind="info"] {
    background: #F0F7FF !important;
    border: 1px solid #BFD5F5 !important;
}
.stApp .dm-empty-state,
.stApp .dm-empty-state *,
.stApp .dm-status-text,
.stApp .dm-status-text *,
.stApp [class*="empty-state"],
.stApp [class*="empty-state"] *,
.stApp [class*="status"],
.stApp [class*="status"] * {
    color: #26364D !important;
    opacity: 1 !important;
}
.stApp [style*="background:#ECFDF5"],
.stApp [style*="background: #ECFDF5"],
.stApp [style*="background-color:#ECFDF5"],
.stApp [style*="background-color: #ECFDF5"] {
    color: #17324D !important;
}
.stApp [style*="background:#ECFDF5"] *,
.stApp [style*="background: #ECFDF5"] *,
.stApp [style*="background-color:#ECFDF5"] *,
.stApp [style*="background-color: #ECFDF5"] * {
    color: #17324D !important;
}

</style>
"""


def inject_global_styles() -> None:
    """Inject DocuMind's enterprise SaaS stylesheet once per render."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def render_brand_logo_svg(size: int = 32) -> str:
    """Return the geometric royal-blue hexagon/cube logo SVG matching the Nexora reference."""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 36 36" fill="none" '
        'xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">'
        '<defs><linearGradient id="dmLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse">'
        '<stop stop-color="#2563EB"/><stop offset="1" stop-color="#38BDF8"/></linearGradient></defs>'
        '<path d="M18 3L31 10.5V25.5L18 33L5 25.5V10.5L18 3Z" fill="url(#dmLogoGrad)"/>'
        '<path d="M18 9.2L25.4 13.5V22.5L18 26.8L10.6 22.5V13.5L18 9.2Z" stroke="white" stroke-width="1.9" '
        'stroke-linejoin="round" fill="rgba(255,255,255,0.16)"/>'
        '<circle cx="18" cy="18" r="2.5" fill="white"/>'
        '</svg>'
    )


def _sparkline_svg(stroke: str, fill: str, points: Optional[List[int]] = None) -> str:
    """Render a sparkline SVG from real series values or a subtle flat baseline."""
    if not points or len(points) < 2 or max(points) == 0:
        return (
            '<svg viewBox="0 0 180 34" width="100%" height="30" preserveAspectRatio="none" '
            'xmlns="http://www.w3.org/2000/svg">'
            f'<line x1="0" y1="26" x2="180" y2="26" stroke="{stroke}" stroke-opacity="0.28" '
            'stroke-width="2" stroke-dasharray="4 4"/>'
            '</svg>'
        )

    max_v = max(points) or 1
    n = len(points)
    coords = []
    for i, val in enumerate(points):
        x = (i / (n - 1)) * 180.0
        y = 30.0 - (val / max_v) * 22.0
        coords.append((x, y))

    d_parts = [f"{coords[0][0]:.1f},{coords[0][1]:.1f}"]
    for i in range(1, len(coords)):
        x0, y0 = coords[i - 1]
        x1, y1 = coords[i]
        cx = (x0 + x1) / 2.0
        d_parts.append(f"C{cx:.1f},{y0:.1f} {cx:.1f},{y1:.1f} {x1:.1f},{y1:.1f}")
    line_path = " ".join(d_parts)
    area_path = f"M0,34 L{line_path} L180,34 Z"

    return (
        '<svg viewBox="0 0 180 34" width="100%" height="30" preserveAspectRatio="none" '
        'xmlns="http://www.w3.org/2000/svg">'
        f'<path d="{area_path}" fill="{fill}"/>'
        f'<path d="M{line_path}" fill="none" stroke="{stroke}" stroke-width="2.1" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
    )


def render_kpi_card_html(
    label: str,
    value: str,
    sub_text: str,
    icon_name: str,
    tone: str = "blue",
    trend_series: Optional[List[int]] = None,
) -> str:
    """Build a single KPI card matching the Nexora reference metric cards."""
    palette = {
        "blue": ("#EFF6FF", "#2563EB", "#3B82F6", "rgba(59,130,246,0.12)"),
        "purple": ("#F3E8FF", "#7C3AED", "#8B5CF6", "rgba(139,92,246,0.12)"),
        "green": ("#ECFDF5", "#059669", "#10B981", "rgba(16,185,129,0.12)"),
        "amber": ("#FFFBEB", "#D97706", "#F59E0B", "rgba(245,158,11,0.12)"),
    }
    icon_bg, icon_fg, stroke, fill = palette.get(tone, palette["blue"])
    icon_svg = lucide_svg(icon_name, size=15, color=icon_fg, stroke_width=2.0)
    spark = _sparkline_svg(stroke, fill, trend_series)
    return (
        '<div class="dm-kpi-card">'
        '<div>'
        '<div class="dm-kpi-head">'
        f'<span class="dm-kpi-icon" style="background:{icon_bg};">{icon_svg}</span>'
        f'<span class="dm-kpi-label">{html.escape(label)}</span>'
        '</div>'
        f'<div class="dm-kpi-val">{html.escape(value)}</div>'
        f'<div class="dm-kpi-sub">{html.escape(sub_text)}</div>'
        '</div>'
        f'{spark}'
        '</div>'
    )


def render_health_donut_html(
    indexed_count: int,
    pending_count: int,
    failed_count: int,
) -> str:
    """Render the right-rail Knowledge Health SVG donut card using real document counts."""
    total = indexed_count + pending_count + failed_count
    pct = round((indexed_count / total) * 100) if total > 0 else 0
    radius = 40
    circumference = 2 * 3.14159265 * radius

    if total > 0:
        green_len = circumference * (indexed_count / total)
        amber_len = circumference * (pending_count / total)
        red_len = circumference * (failed_count / total)
        idx_pct = round((indexed_count / total) * 100)
        pen_pct = round((pending_count / total) * 100)
        fail_pct = round((failed_count / total) * 100)
        center_label = "Healthy" if failed_count == 0 and pending_count == 0 else "Status"
    else:
        green_len = amber_len = red_len = 0.0
        idx_pct = pen_pct = fail_pct = 0
        center_label = "Empty"

    rows = [
        ("Indexed", f"{indexed_count} ({idx_pct}%)", "#22C55E"),
        ("Pending", f"{pending_count} ({pen_pct}%)", "#F59E0B"),
        ("Failed", f"{failed_count} ({fail_pct}%)", "#EF4444"),
    ]

    row_html = "".join(
        f'<div style="display:flex;align-items:center;justify-content:space-between;gap:0.4rem;margin:0.38rem 0;font-size:0.79rem;">'
        f'<span style="color:#475569;display:flex;align-items:center;gap:0.4rem;white-space:nowrap;">'
        f'<span class="dm-dot" style="background:{color};"></span>{html.escape(title)}</span>'
        f'<span style="font-weight:700;color:#0F172A;white-space:nowrap;">{html.escape(val)}</span>'
        f'</div>'
        for title, val, color in rows
    )

    arcs = []
    if green_len > 0.5:
        arcs.append(
            f'<circle cx="52" cy="52" r="40" fill="none" stroke="#22C55E" stroke-width="10" stroke-linecap="round" '
            f'stroke-dasharray="{green_len:.1f} {circumference:.1f}" transform="rotate(-90 52 52)"/>'
        )
    if amber_len > 0.5:
        arcs.append(
            f'<circle cx="52" cy="52" r="40" fill="none" stroke="#F59E0B" stroke-width="10" '
            f'stroke-dasharray="{amber_len:.1f} {circumference:.1f}" stroke-dashoffset="-{green_len:.1f}" transform="rotate(-90 52 52)"/>'
        )
    if red_len > 0.5:
        arcs.append(
            f'<circle cx="52" cy="52" r="40" fill="none" stroke="#EF4444" stroke-width="10" '
            f'stroke-dasharray="{red_len:.1f} {circumference:.1f}" stroke-dashoffset="-{green_len + amber_len:.1f}" transform="rotate(-90 52 52)"/>'
        )

    return (
        '<div class="dm-card dm-health-card" style="height:100%;min-height:142px;display:flex;flex-direction:column;justify-content:space-between;">'
        '<div style="font-size:0.92rem;font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Knowledge Health</div>'
        '<div style="display:flex;align-items:center;flex-wrap:wrap;gap:0.85rem;">'
        '<div style="position:relative;width:96px;height:96px;flex-shrink:0;">'
        '<svg viewBox="0 0 104 104" width="96" height="96">'
        '<circle cx="52" cy="52" r="40" fill="none" stroke="#EEF2F7" stroke-width="10"/>'
        + "".join(arcs)
        + '</svg>'
        '<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;">'
        f'<span style="font-size:1.18rem;font-weight:700;color:#0F172A;line-height:1;">{pct}%</span>'
        f'<span style="font-size:0.68rem;color:#64748B;margin-top:2px;">{html.escape(center_label)}</span>'
        '</div>'
        '</div>'
        f'<div style="flex:1;min-width:110px;">{row_html}</div>'
        '</div>'
        '</div>'
    )


def file_badge_html(file_type: str) -> str:
    ft = (file_type or "").lower()
    if ft == "pdf":
        return '<span class="dm-file-icon" style="background:#FEE2E2;color:#DC2626;">PDF</span>'
    if ft == "docx":
        return '<span class="dm-file-icon" style="background:#DBEAFE;color:#2563EB;">DOC</span>'
    if ft == "txt":
        return '<span class="dm-file-icon" style="background:#E2E8F0;color:#334155;">TXT</span>'
    return '<span class="dm-file-icon" style="background:#F1F5F9;color:#475569;">FILE</span>'


def type_pill_html(file_type: str) -> str:
    ft = (file_type or "").upper()
    if ft == "PDF":
        return '<span class="dm-type-pill" style="background:#FEF2F2;color:#DC2626;">PDF</span>'
    if ft == "DOCX":
        return '<span class="dm-type-pill" style="background:#EFF6FF;color:#2563EB;">DOCX</span>'
    return f'<span class="dm-type-pill" style="background:#F1F5F9;color:#475569;">{html.escape(ft)}</span>'


def status_pill_html(status: str) -> str:
    st_low = (status or "Indexed").lower()
    if st_low == "indexed":
        dot = "#22C55E"
    elif st_low == "pending":
        dot = "#F59E0B"
    else:
        dot = "#EF4444"
    return (
        f'<span class="dm-status-pill">'
        f'<span class="dm-dot" style="background:{dot};"></span>{html.escape(status or "Indexed")}'
        f'</span>'
    )


def mini_bars_svg(ratio: float) -> str:
    """Render the mini blue equalizer bars for knowledge chunk density."""
    ratio = max(0.15, min(1.0, ratio))
    heights = [0.4, 0.75, 0.55, 0.95, 0.65, 0.85, 0.5, 0.35]
    bars = []
    for idx, h in enumerate(heights):
        bar_h = max(3, int(round(16 * h * ratio)))
        y = 18 - bar_h
        color = "#2563EB" if idx < 5 else "#93C5FD"
        bars.append(f'<rect x="{idx * 5}" y="{y}" width="3" height="{bar_h}" rx="1.5" fill="{color}"/>')
    return '<svg width="42" height="18" viewBox="0 0 42 18" xmlns="http://www.w3.org/2000/svg">' + "".join(bars) + '</svg>'


def navigate_to(page: str) -> None:
    """Update active page state without touching any instantiated widget keys."""
    st.session_state["current_page"] = page


def render_top_header(
    recent_events: Optional[List[Dict]] = None,
    llm_status: Tuple[bool, str] = (True, "Ready"),
    default_search: str = "",
) -> str:
    """Render the compact top navigation bar matching the Nexora reference."""
    current_page = st.session_state.get("current_page", "Dashboard")
    user_name = st.session_state.get("current_user", "admin")
    initials = "".join(p[0].upper() for p in user_name.split()[:2]) or "AD"

    col_title, col_search, col_bell, col_help, col_add, col_user = st.columns(
        [1.2, 2.55, 0.45, 0.45, 1.15, 0.5], gap="small"
    )

    with col_title:
        st.markdown(
            '<span class="dm-topbar-marker" style="display:none;"></span>'
            '<div style="padding-top:0.38rem;font-size:0.82rem;color:#64748B;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'
            'DocuMind <span style="color:#CBD5E1;margin:0 0.25rem;">/</span> '
            f'<span style="color:#0F172A;">{html.escape(current_page)}</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    with col_search:
        query = st.text_input(
            "Global Document Search",
            value=default_search,
            placeholder="Search documents by name or type...   (⌘ K)",
            label_visibility="collapsed",
            key="global_top_search",
        )

    with col_bell:
        with st.popover("", icon=":material/notifications:", help="Recent workspace activity", use_container_width=True):
            st.markdown("**Recent Notifications**")
            if recent_events:
                for ev in recent_events[:5]:
                    st.markdown(f"- **{ev.get('title', 'Event')}**")
                    if ev.get("detail"):
                        st.caption(ev["detail"])
            else:
                st.caption("No recent activity events yet.")

    with col_help:
        with st.popover("", icon=":material/help:", help="Workspace Help & Grounding Guide", use_container_width=True):
            st.markdown("**DocuMind Help**")
            st.caption(
                "- **Supported formats:** PDF (`.pdf`) and Word (`.docx`) up to 100 MB.\n"
                "- **Hybrid Retrieval:** Combines FAISS semantic search and BM25 keyword search.\n"
                "- **Citations:** Every AI answer cites exact document names and page numbers."
            )

    with col_add:
        if st.button("Add Document", icon=":material/add:", type="primary", use_container_width=True, key="top_add_doc_btn"):
            navigate_to("Upload Documents")
            st.rerun()

    with col_user:
        with st.popover(initials, help=f"Signed in as {user_name}", use_container_width=True):
            st.markdown(f"**{user_name}**")
            ok, status_msg = llm_status
            st.caption(f"LLM: {status_msg}")
            if st.button("Settings", use_container_width=True, key="top_user_settings"):
                navigate_to("Settings")
                st.rerun()
            if st.button("Sign Out", use_container_width=True, key="top_user_logout"):
                st.session_state["authenticated"] = False
                st.rerun()

    return query.strip()
