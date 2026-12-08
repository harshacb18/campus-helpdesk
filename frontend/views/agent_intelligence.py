import streamlit as st

from frontend.components import icon, page_header, status_chip
from integrations.policy_conflict import langgraph_runtime_status


def render(api) -> None:
    langgraph_available, langgraph_detail = langgraph_runtime_status()
    workflow_status = "Ready / idle" if langgraph_available else "Unavailable · local fallback active"
    st.markdown(
        page_header("Agent Intelligence", "Observe the specialist workflow behind each verified response", "Live architecture"),
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="workflow"><div class="panel-title"><h3>LangGraph enquiry workflow</h3>'
        '<span>Monitoring view · no execution running</span></div>'
        '<div class="workflow-canvas">',
        unsafe_allow_html=True,
    )

    agents = [
        ("ENQUIRY AGENT", "Understand & retrieve", "Classifies the question and performs RAG retrieval.", "Retrieval", "Idle"),
        ("POLICY SPECIALIST", "Compare policy evidence", "Compares retrieved circulars and flags contradictory requirements.", "Comparison", "Local fallback"),
        ("RESPONSE REVIEWER", "Review accuracy", "Checks citations, unsupported claims, and final response quality.", "Review", "Idle"),
    ]
    for index, (name, role, responsibility, channel, status) in enumerate(agents):
        st.markdown(
            f'<div class="agent-node"><div class="agent-head"><div class="agent-id">{icon("network" if index else "search", 16)}</div>'
            f'<div><h4>{name}</h4><small>{role}</small></div></div>'
            f'<p>{responsibility}</p><div class="node-summary">{status_chip(status, "success" if status != "Idle" else "neutral")} · {channel}</div></div>',
            unsafe_allow_html=True,
        )
        if index < 2:
            st.markdown('<div class="workflow-line"></div>', unsafe_allow_html=True)
    st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="agent-meta-grid">'
        f'<div class="agent-meta"><span>LangGraph workflow</span><strong>{workflow_status}</strong></div>'
        '<div class="agent-meta"><span>Policy specialist</span><strong>Local conflict comparison</strong></div>'
        '<div class="agent-meta"><span>RAG retrieval</span><strong>Chroma collection</strong></div>'
        '<div class="agent-meta"><span>Human review</span><strong>Approval database</strong></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.4, 1])
    with left:
        st.markdown(
            '<div class="panel" style="margin-top:.75rem"><div class="panel-title"><h3>Current execution</h3>'
            '<span>No active enquiry</span></div><div class="empty-state" style="min-height:210px"><div>'
            '<div class="empty-state-icon">' + icon("network", 22) +
            '</div><h3>Agent workflow is idle</h3><p>Ask a question to begin real execution and monitoring.</p></div></div></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            '<div class="panel" style="margin-top:.75rem"><div class="panel-title"><h3>System communication</h3>'
            '<span>Configuration</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="activity-row"><div class="activity-mark">' + icon("network", 14) +
            '</div><div class="activity-copy"><strong>Conflict workflow</strong>'
            f'<span>{langgraph_detail if not langgraph_available else "LangGraph StateGraph available"}</span></div>'
            f'<span class="status-chip {"success" if langgraph_available else "warning"}">'
            f'{"Ready" if langgraph_available else "Fallback"}</span></div>'
            '<div class="activity-row"><div class="activity-mark">' + icon("shield-check", 14) +
            '</div><div class="activity-copy"><strong>Policy specialist</strong>'
            '<span>Local comparison for conflicting sample circulars</span></div>'
            '<span class="status-chip neutral">Local</span></div>'
            '<div class="activity-row"><div class="activity-mark">' + icon("library", 14) +
            '</div><div class="activity-copy"><strong>Vector retrieval</strong><span>Chroma persistent store</span></div>'
            '<span class="status-chip success">Local</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)
