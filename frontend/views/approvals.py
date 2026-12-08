import json
from html import escape

import streamlit as st

from integrations import database
from frontend.components import icon, page_header, status_chip


DEMO_CASE = {
    "enquiry_id": "DEMO-CASE-001",
    "student_question": "Can I repeat a course after the published semester deadline?",
    "category": "Academic Support",
    "approval_status": "pending",
    "final_response": "A repeat registration may be considered only with documented approval and after verification of the current policy exception window.",
    "demo": True,
}


def _is_sample_case(case: dict) -> bool:
    if case.get("demo"):
        return True
    try:
        return bool(json.loads(case.get("state_json") or "{}").get("demo_data"))
    except json.JSONDecodeError:
        return False


def render(api) -> None:
    st.markdown(
        page_header("Human Approval Center", "Review high-impact responses before release", "Awaiting human review"),
        unsafe_allow_html=True,
    )
    pending = [
        row for row in api.list_enquiries(100)
        if str(row.get("approval_status", "")).lower() in ("pending", "pending_approval", "pending_verification")
    ]
    cases = pending + ([DEMO_CASE] if not pending else [])
    if not cases:
        st.markdown(
            '<div class="panel"><div class="empty-state"><div><div class="empty-state-icon">' +
            icon("shield-check", 22) + '</div><h3>No cases awaiting approval</h3>'
            '<p>Policy-sensitive enquiries will appear here.</p></div></div></div>',
            unsafe_allow_html=True,
        )
        return

    selected_id = st.session_state.get("approval_selected", cases[0]["enquiry_id"])
    if selected_id not in [case["enquiry_id"] for case in cases]:
        selected_id = cases[0]["enquiry_id"]
    selected = next(case for case in cases if case["enquiry_id"] == selected_id)
    state_details = {}
    if selected.get("state_json"):
        try:
            state_details = json.loads(selected["state_json"])
        except json.JSONDecodeError:
            state_details = {}
    if _is_sample_case(selected):
        st.caption("Demonstration case — synthetic policy conflict, not a real student enquiry")
    conflict_evidence = state_details.get("conflicting_evidence", [])

    left, right = st.columns([1, 2.4])
    with left:
        st.markdown('<div class="case-list">', unsafe_allow_html=True)
        for case in cases:
            active = "active" if case["enquiry_id"] == selected_id else ""
            label = "SAMPLE" if _is_sample_case(case) else "Priority"
            if st.button(
                f"{label}  |  {case['student_question'][:42]}",
                key=f"case-{case['enquiry_id']}",
                use_container_width=True,
            ):
                st.session_state.approval_selected = case["enquiry_id"]
                st.rerun()
            st.markdown(
                f'<div class="case-item {active}"><h4>{case.get("category") or "General enquiry"}</h4>'
                f'<p>{case["student_question"][:68]}...</p></div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="case-detail">', unsafe_allow_html=True)
        col_a, col_b = st.columns([1, 1])
        with col_a:
            st.markdown(
                '<div class="detail-section"><h4>Student enquiry</h4>'
                f'<p>{escape(selected["student_question"])}</p></div>',
                unsafe_allow_html=True,
            )
        with col_b:
            st.markdown(
                '<div class="detail-section"><h4>Proposed AI response</h4>'
                f'<p>{escape(selected.get("final_response") or "No answer is proposed while this policy conflict remains unresolved.")}</p></div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="detail-grid" style="margin-top:.65rem">', unsafe_allow_html=True)
        if conflict_evidence:
            evidence_html = "".join(
                '<p><strong>' + escape(str(item.get("document_name", "Source"))) +
                f' · page {escape(str(item.get("page_number", "—")))}</strong><br>'
                + escape(str(item.get("passage", ""))) + '</p>'
                for item in conflict_evidence
            )
        else:
            evidence_html = "<p>No verified passage is attached to this case in the local database.</p>"
        st.markdown(
            '<div class="detail-section"><h4>Retrieved evidence</h4>' + evidence_html + '</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="detail-section"><h4>Policy Specialist findings</h4>'
            f'<p>{escape(str(state_details.get("specialist_findings", "No specialist findings recorded.")))}</p></div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="detail-section" style="margin-top:.65rem"><h4>Reviewer findings</h4>'
            f'<p>{escape(str(state_details.get("reviewer_findings", "Human review is required before approval.")))}</p></div>',
            unsafe_allow_html=True,
        )
        workflow_engine = escape(str(state_details.get("conflict_workflow_engine", "not recorded")))
        st.caption(f"Routing: Human Approval Center · Workflow engine: {workflow_engine}")

        if not selected.get("demo"):
            confirm = st.checkbox("Confirm this decision", key=f"confirm-{selected_id}")
            c1, c2, c3 = st.columns(3)
            with c1:
                if st.button("Approve", use_container_width=True, type="primary", disabled=not confirm):
                    state = dict(state_details)
                    state["enquiry_id"] = selected_id
                    state["human_approval_status"] = "approved"
                    database.update_enquiry(state)
                    st.toast("Enquiry approved")
                    st.rerun()
            with c2:
                if st.button("Request verification", use_container_width=True, disabled=not confirm):
                    state = dict(state_details)
                    state["enquiry_id"] = selected_id
                    state["human_approval_status"] = "pending_verification"
                    state["reviewer_findings"] = "Further verification requested by a human reviewer."
                    database.update_enquiry(state)
                    st.toast("Further verification requested")
                    st.rerun()
            with c3:
                if st.button("Reject", use_container_width=True, disabled=not confirm):
                    state = dict(state_details)
                    state["enquiry_id"] = selected_id
                    state["human_approval_status"] = "rejected"
                    database.update_enquiry(state)
                    st.toast("Enquiry rejected")
                    st.rerun()
        else:
            st.info("This is demonstration data. Approval actions are disabled.")
        st.markdown("</div>", unsafe_allow_html=True)
