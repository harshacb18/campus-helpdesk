from collections import Counter
from datetime import datetime, timedelta

import plotly.graph_objects as go
import streamlit as st

from frontend.components import icon, page_header


def line_chart(enquiries: list[dict]):
    counts = Counter()
    for row in enquiries:
        timestamp = str(row.get("timestamp", ""))
        if len(timestamp) >= 10:
            counts[timestamp[:10]] += 1
    dates = [(datetime.utcnow().date() - timedelta(days=i)) for i in range(13, -1, -1)]
    values = [counts[str(date)] for date in dates]
    fig = go.Figure(go.Scatter(
        x=[str(date) for date in dates],
        y=values,
        mode="lines",
        line=dict(color="#5267e8", width=2.5),
        fill="tozeroy",
        fillcolor="rgba(82,103,232,.08)",
        hovertemplate="%{x}<br>%{y} enquiries<extra></extra>",
    ))
    fig.update_layout(
        height=260,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, tickfont=dict(size=9, color="#9aa1b2")),
        yaxis=dict(gridcolor="#edf0f5", tickfont=dict(size=9, color="#9aa1b2")),
        hoverlabel=dict(bgcolor="#10182f", font=dict(color="#fff", size=10)),
    )
    return fig


def render(api) -> None:
    st.markdown(
        page_header("Administration", "Institution-wide enquiry and service intelligence", "Analytics"),
        unsafe_allow_html=True,
    )
    enquiries = api.list_enquiries(500)
    total = len(enquiries)
    resolved = sum(1 for row in enquiries if row.get("approval_status") in ("approved", "resolved"))
    pending = sum(1 for row in enquiries if str(row.get("approval_status", "")).lower() in ("pending", "pending_approval"))
    escalated = sum(1 for row in enquiries if "escalat" in str(row.get("approval_status", "")).lower())

    metrics = [
        ("Total enquiries", total, "Local record count", "messages-square"),
        ("Resolved enquiries", resolved, "Local resolved status", "check"),
        ("Pending approvals", pending, "Awaiting review", "clock"),
        ("Escalated cases", escalated, "Requires attention", "shield-check"),
    ]
    cols = st.columns(4)
    for col, (label, value, detail, icon_name) in zip(cols, metrics):
        with col:
            st.markdown(
                '<div class="metric-card"><div class="metric-top">'
                f'<span class="metric-label">{label}</span><span class="metric-icon">{icon(icon_name, 15)}</span>'
                '</div><div class="metric-value">' + str(value) +
                f'</div><div class="metric-change">{detail}</div></div>',
                unsafe_allow_html=True,
            )

    left, right = st.columns([1.75, 1])
    with left:
        st.markdown(
            '<div class="panel"><div class="panel-title"><h3>Enquiry volume</h3><span>Last 14 days · local records</span></div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(line_chart(enquiries), use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        categories = Counter(row.get("category") or "General" for row in enquiries)
        labels = list(categories.keys()) or ["No local categories"]
        values = list(categories.values()) or [1]
        fig = go.Figure(go.Pie(
            labels=labels,
            values=values,
            hole=.68,
            marker=dict(colors=["#5267e8", "#8b5cf6", "#32a89a", "#dda34a", "#98a2b9"]),
            textinfo="none",
        ))
        fig.update_layout(
            height=260,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
            legend=dict(orientation="h", y=-0.08, font=dict(size=9, color="#747d92")),
        )
        st.markdown(
            '<div class="panel"><div class="panel-title"><h3>Category distribution</h3><span>Local records</span></div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    a, b = st.columns(2)
    with a:
        st.markdown(
            '<div class="panel"><div class="panel-title"><h3>Agent performance</h3><span>No live telemetry configured</span></div>'
            '<div class="empty-state" style="min-height:170px"><div><div class="empty-state-icon">' +
            icon("network", 22) + '</div><h3>Waiting for agent telemetry</h3>'
            '<p>Live latency and success metrics will appear when the backend provides telemetry.</p></div></div></div>',
            unsafe_allow_html=True,
        )
    with b:
        st.markdown(
            '<div class="panel"><div class="panel-title"><h3>Approval statistics</h3><span>Local approval records</span></div>',
            unsafe_allow_html=True,
        )
        for label, value, tone in [
            ("Approved", resolved, "success"),
            ("Pending", pending, "warning"),
            ("Escalated", escalated, "danger"),
        ]:
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;padding:.48rem 0;border-top:1px solid #f0f2f6">'
                f'<span style="font-size:11px;color:#69718a">{label}</span>'
                f'<strong style="font-size:12px">{value}</strong></div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)
