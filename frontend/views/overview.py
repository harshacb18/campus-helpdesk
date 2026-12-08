import json
from datetime import datetime

import streamlit as st

from frontend.components import icon, page_header


def render(api) -> None:
    st.markdown(
        page_header("Overview", "Monday, 8 December 2026", "Live workspace"),
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="hero">
          <div class="hero-copy">
            <div class="hero-kicker">Campus intelligence</div>
            <h2>Your Campus.<br><span>Reimagined with Intelligence.</span></h2>
            <p class="hero-subtitle">One intelligent destination for academic assistance, institutional policies, and student support.</p>
          </div>
          <div class="hero-visual" aria-hidden="true">
            <div class="orb"><div class="orb-core"></div></div>
            <span class="node n1"></span><span class="node n2"></span>
            <span class="node n3"></span><span class="node n4"></span>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    with st.form("hero_query", clear_on_submit=False):
        c1, c2 = st.columns([5, 1])
        with c1:
            question = st.text_input(
                "Ask Campus AI",
                placeholder="Ask about policies, courses, tuition, or campus services...",
                label_visibility="collapsed",
            )
        with c2:
            submitted = st.form_submit_button("Ask Campus AI", use_container_width=True)
    if submitted and question.strip():
        st.session_state.messages.append({"role": "user", "content": question.strip(), "category": ""})
        st.session_state.active_page = "Ask AI"
        st.rerun()

    st.markdown(
        '<div class="section-heading"><div><h3>Explore by category</h3><p>Choose a space to begin</p></div></div>',
        unsafe_allow_html=True,
    )
    categories = [
        ("Academic Support", "Tutoring, courses & examinations", "blue", "book-open"),
        ("Campus Policies", "Official rules & regulations", "violet", "shield-check"),
        ("Student Services", "Facilities, housing & wellbeing", "teal", "messages-square"),
        ("Administration", "Admissions & institutional records", "amber", "library"),
    ]
    cols = st.columns(4)
    for col, (title, text, tone, icon_name) in zip(cols, categories):
        with col:
            with st.container(border=True):
                st.markdown(
                    f'<div class="category {tone}"><div class="category-icon">{icon(icon_name)}</div>'
                    f'<h4>{title}</h4><p>{text}</p></div>',
                    unsafe_allow_html=True,
                )
                if st.button("Explore", key=f"category-{title}", use_container_width=True):
                    st.session_state.messages.append(
                        {"role": "user", "content": f"What can you help me with regarding {title.lower()}?", "category": title}
                    )
                    st.session_state.active_page = "Ask AI"
                    st.rerun()

    enquiries = api.list_enquiries(20)
    total = len(enquiries)
    resolved = sum(1 for row in enquiries if row.get("approval_status") in ("approved", "resolved"))
    pending = sum(1 for row in enquiries if row.get("approval_status") in ("pending", "pending_approval"))
    escalation = sum(1 for row in enquiries if "escalat" in str(row.get("approval_status", "")).lower())

    st.markdown(
        '<div class="section-heading"><div><h3>Workspace pulse</h3><p>Current local workspace activity</p></div>'
        '<span class="status-chip neutral">LOCAL DATA</span></div>',
        unsafe_allow_html=True,
    )
    metrics = [
        ("Total enquiries", total, "+12.4%", "messages-square"),
        ("Resolved", resolved, "+8.2%", "check"),
        ("Pending approvals", pending, "Needs review", "clock"),
        ("Escalated cases", escalation, "Monitored", "shield-check"),
    ]
    cols = st.columns(4)
    for col, (label, value, change, icon_name) in zip(cols, metrics):
        with col:
            st.markdown(
                '<div class="metric-card"><div class="metric-top">'
                f'<span class="metric-label">{label}</span><span class="metric-icon">{icon(icon_name, 15)}</span>'
                '</div>'
                f'<div class="metric-value">{value}</div><div class="metric-change">{change}</div></div>',
                unsafe_allow_html=True,
            )

    lower_left, lower_right = st.columns([1.55, 1])
    with lower_left:
        st.markdown('<div class="panel"><div class="panel-title"><h3>Recent activity</h3><span>Latest workspace events</span></div>', unsafe_allow_html=True)
        if enquiries:
            for row in enquiries[:5]:
                question = row.get("student_question", "Untitled enquiry")
                timestamp = row.get("timestamp", "")
                st.markdown(
                    '<div class="activity-row"><div class="activity-mark">' + icon("messages-square", 14) +
                    '</div><div class="activity-copy">' +
                    f'<strong>{question[:58]}</strong><span>{row.get("category") or "General enquiry"} · {row.get("approval_status") or "not required"}</span>' +
                    f'</div><div class="activity-time">{timestamp[:10] if timestamp else "Recent"}</div></div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="empty-state"><div><div class="empty-state-icon">' + icon("messages-square", 22) +
                '</div><h3>No enquiries yet</h3><p>Ask Campus AI to start the first enquiry.</p></div></div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with lower_right:
        st.markdown(
            '<div class="panel"><div class="panel-title"><h3>Quick access</h3><span>Essential services</span></div>',
            unsafe_allow_html=True,
        )
        for title, sub, icon_name in [
            ("Academic calendar", "Dates & examination schedules", "clock"),
            ("Policy library", "Official institutional documents", "library"),
            ("Student support", "Housing, wellbeing & services", "messages-square"),
        ]:
            if st.button(title, key=f"quick-{title}", use_container_width=True):
                st.session_state.active_page = "Knowledge Library" if "Policy" in title else "Ask AI"
                st.rerun()
            st.caption(sub)
        st.markdown("</div>", unsafe_allow_html=True)


def render_enquiries(api) -> None:
    st.markdown(page_header("My Enquiries", "Track questions and campus support responses", "Personal"), unsafe_allow_html=True)
    enquiries = api.list_enquiries()
    if not enquiries:
        st.markdown(
            '<div class="panel"><div class="empty-state"><div><div class="empty-state-icon">' +
            icon("messages-square", 22) + '</div><h3>No enquiry history</h3><p>New conversations will appear here.</p></div></div></div>',
            unsafe_allow_html=True,
        )
        return
    tab1, tab2, tab3 = st.tabs(["All", "In progress", "Resolved"])
    for tab, statuses in ((tab1, None), (tab2, ("pending", "pending_approval")), (tab3, ("approved", "resolved", "not_required"))):
        with tab:
            for row in enquiries:
                status = str(row.get("approval_status") or "not_required")
                if statuses and status not in statuses:
                    continue
                st.markdown(
                    '<div class="panel" style="margin-bottom:.6rem"><div class="panel-title">'
                    f'<h3>{row.get("student_question", "Untitled enquiry")}</h3>'
                    f'<span>{row.get("timestamp", "")[:10]}</span></div>'
                    f'<p style="font-size:11px;color:#69718a">{row.get("final_response") or "Response processing or awaiting policy review."}</p></div>',
                    unsafe_allow_html=True,
                )
