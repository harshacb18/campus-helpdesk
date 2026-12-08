from pathlib import Path
import sys

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.api_service import APIService
from frontend.components import icon
from frontend.design import inject_styles
from frontend.views import (
    administration,
    agent_intelligence,
    approvals,
    ask_ai,
    knowledge,
    overview,
)


st.set_page_config(
    page_title="Campus AI",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()

if "active_page" not in st.session_state:
    st.session_state.active_page = "Overview"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "show_demo" not in st.session_state:
    st.session_state.show_demo = True


def navigate(label: str) -> None:
    st.session_state.active_page = label


api = APIService()
health = api.health()
if health["source"] == "local":
    system_label = "Local workspace ready"
    system_meta = "SQLite and Chroma available"
elif health["connected"]:
    system_label = "API system operational"
    system_meta = "Backend health endpoint reachable"
else:
    system_label = "API unavailable"
    system_meta = "Using local project data"

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
          <div class="brand-mark" aria-hidden="true">
            <span></span><span></span><span></span>
          </div>
          <div>
            <div class="brand-name">Campus<span>AI</span></div>
            <div class="brand-subtitle">Helpdesk intelligence</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="nav-label">WORKSPACE</div>', unsafe_allow_html=True)

    nav_items = [
        ("Overview", "layout-dashboard"),
        ("Ask AI", "sparkles"),
        ("My Enquiries", "messages-square"),
        ("Administration", "chart-no-axes-combined"),
        ("Approval Center", "shield-check"),
        ("Knowledge Library", "library"),
        ("Agent Intelligence", "network"),
    ]
    for label, icon_name in nav_items:
        active = st.session_state.active_page == label
        if st.button(
            label,
            key=f"nav-{label}",
            use_container_width=True,
            type="primary" if active else "secondary",
        ):
            navigate(label)
            st.rerun()

    st.markdown('<div class="sidebar-spacer"></div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="system-card">
          <div class="system-row"><span class="status-dot"></span><span>{system_label}</span></div>
          <div class="system-meta">{system_meta}</div>
        </div>
        <div class="profile-card">
          <div class="avatar">HC</div>
          <div class="profile-copy">
            <div class="profile-name">Harsha CB</div>
            <div class="profile-role">Campus administrator</div>
          </div>
          <div class="profile-more">•••</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


active = st.session_state.active_page
if active == "Overview":
    overview.render(api)
elif active == "Ask AI":
    ask_ai.render(api)
elif active == "My Enquiries":
    overview.render_enquiries(api)
elif active == "Administration":
    administration.render(api)
elif active == "Approval Center":
    approvals.render(api)
elif active == "Knowledge Library":
    knowledge.render(api)
elif active == "Agent Intelligence":
    agent_intelligence.render(api)
