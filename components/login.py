import hashlib
import hmac
import streamlit as st

from config.settings import AUTH_ENABLED, DEMO_PASSWORD, DEMO_USERNAME
from components.styles import render_brand_logo_svg


def render_login_page() -> None:
    """Render the centered enterprise authentication card matching the DocuMind design system."""
    st.markdown(
        """
<style>
section[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"],
button[data-testid="stExpandSidebarButton"] { display: none !important; }
.stApp, [data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at 50% 0%, #EFF6FF 0%, #F4F7FC 52%, #FFFFFF 100%) !important;
}
</style>
""",
        unsafe_allow_html=True,
    )

    logo_svg = render_brand_logo_svg(size=40)

    with st.container(border=True):
        st.markdown(
            f"""
<div class="dm-login-card-header">
  <div style="display:inline-flex;align-items:center;justify-content:center;gap:0.6rem;margin-bottom:1.05rem;">
    {logo_svg}
    <span style="font-size:1.25rem;font-weight:800;color:#0F172A;letter-spacing:-0.02em;">DocuMind</span>
  </div>
  <div class="dm-login-title">Welcome Back</div>
  <p style="font-size:0.86rem;color:#64748B;margin:0.35rem 0 0 0;text-align:center;">Sign in to your document intelligence workspace</p>
</div>
""",
            unsafe_allow_html=True,
        )

        with st.form("login_form", border=False):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)

            if submitted:
                with st.spinner("Verifying credentials..."):
                    expected_hash = hashlib.sha256(DEMO_PASSWORD.encode()).hexdigest()
                    given_hash = hashlib.sha256(password.encode()).hexdigest()
                    if username.strip() == DEMO_USERNAME and hmac.compare_digest(given_hash, expected_hash):
                        st.session_state["authenticated"] = True
                        st.session_state["current_user"] = username.strip()
                        st.rerun()
                    else:
                        st.error("Invalid username or password. Please check your credentials and try again.")

        if not AUTH_ENABLED:
            if st.button("Continue in Demo Mode", use_container_width=True, key="demo_continue_btn"):
                st.session_state["authenticated"] = True
                st.session_state["current_user"] = DEMO_USERNAME
                st.rerun()

    st.markdown(
        '<div class="dm-login-tagline">Your documents. Your knowledge. One intelligent workspace.</div>',
        unsafe_allow_html=True,
    )
