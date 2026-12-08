import re
from typing import TypedDict
import warnings

from integrations import database


class ConflictState(TypedDict, total=False):
    question: str
    evidence: list[dict]
    specialist_findings: str
    reviewer_findings: str
    conflict_detected: bool
    route: str
    approval_enquiry_id: str
    workflow_engine: str


def _compare_policies(state: ConflictState) -> ConflictState:
    circulars = []
    for passage in state.get("evidence", []):
        text = passage.get("text", "")
        circular_match = re.search(
            r"\bCircular\s*(?:[-:]\s*)?([AB])\b",
            text,
            re.IGNORECASE,
        )
        attendance_match = re.search(
            r"minimum\s+attendance(?:\s+requirement)?\s*(?:is|of|:)?\s*(\d{2,3})\s*%",
            text,
            re.IGNORECASE,
        )
        if circular_match and attendance_match:
            circulars.append({
                "circular": f"Circular {circular_match.group(1).upper()}",
                "percentage": int(attendance_match.group(1)),
                "filename": passage.get("document_name", ""),
                "document_name": passage.get("document_name", ""),
                "page_number": passage.get("page_number"),
                "passage": text,
                "text": text,
            })

    unique = {item["circular"][-1]: item for item in circulars}
    conflict = (
        "A" in unique
        and "B" in unique
        and unique["A"]["percentage"] != unique["B"]["percentage"]
    )
    if conflict:
        findings = (
            f'{unique["A"]["circular"]} states a minimum of {unique["A"]["percentage"]}% '
            f'({unique["A"]["filename"]}, page {unique["A"]["page_number"]}); '
            f'{unique["B"]["circular"]} states {unique["B"]["percentage"]}% '
            f'({unique["B"]["filename"]}, page {unique["B"]["page_number"]}). '
            "The requirements contradict each other; neither can be selected as authoritative."
        )
    else:
        findings = "The retrieved passages did not establish a conflict between both circulars."

    return {
        **state,
        "evidence": list(unique.values()),
        "conflict_detected": conflict,
        "specialist_findings": findings,
    }


def _review_response(state: ConflictState) -> ConflictState:
    if state.get("conflict_detected"):
        reviewer_findings = (
            "Unresolved contradiction detected. No policy answer is safe to approve "
            "until an authorized administrator confirms the current requirement."
        )
        route = "human_approval"
    else:
        reviewer_findings = "No contradictory requirements were found in the supplied evidence."
        route = "complete"
    return {**state, "reviewer_findings": reviewer_findings, "route": route}


def _route(state: ConflictState) -> str:
    return state.get("route", "complete")


def _create_approval_case(state: ConflictState) -> ConflictState:
    enquiry_id = "sample-attendance-conflict-review"
    existing = database.get_enquiry(enquiry_id)
    if existing is None:
        database.create_enquiry({
            "enquiry_id": enquiry_id,
            "student_question": state.get("question", "What is the minimum attendance required?"),
            "enquiry_category": "Conflicting sample policies",
            "human_approval_status": "pending_approval",
            "final_response": None,
            "email_verified": False,
            "conflict_detected": True,
            "specialist_findings": state.get("specialist_findings", ""),
            "reviewer_findings": state.get("reviewer_findings", ""),
            "conflicting_evidence": state.get("evidence", []),
            "demo_data": True,
            "conflict_workflow_engine": state.get("workflow_engine", ""),
        })
    return {**state, "approval_enquiry_id": enquiry_id}


def build_conflict_workflow():
    from langgraph.graph import END, START, StateGraph

    graph = StateGraph(ConflictState)
    graph.add_node("policy_specialist", _compare_policies)
    graph.add_node("reviewer", _review_response)
    graph.add_node("human_approval", _create_approval_case)
    graph.add_edge(START, "policy_specialist")
    graph.add_edge("policy_specialist", "reviewer")
    graph.add_conditional_edges(
        "reviewer",
        _route,
        {"human_approval": "human_approval", "complete": END},
    )
    graph.add_edge("human_approval", END)
    return graph.compile()


def langgraph_runtime_status() -> tuple[bool, str]:
    try:
        from langgraph.graph import StateGraph
    except ImportError as error:
        return False, str(error)
    return True, "LangGraph StateGraph is importable."


def review_conflict(question: str, evidence: list[dict]) -> ConflictState:
    initial_state: ConflictState = {
        "question": question,
        "evidence": evidence,
        "workflow_engine": "LangGraph",
    }
    try:
        return build_conflict_workflow().invoke(initial_state)
    except ImportError as error:
        warnings.warn(
            f"LangGraph could not be loaded ({error}); using explicit local workflow fallback.",
            RuntimeWarning,
            stacklevel=2,
        )
        initial_state["workflow_engine"] = "local_fallback"
        result = _compare_policies(initial_state)
        result = _review_response(result)
        if result.get("route") == "human_approval":
            result = _create_approval_case(result)
        return result
