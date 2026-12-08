from integrations import database
from integrations.policy_conflict import review_conflict


def _passage(circular: str, percentage: int, page_number: int) -> dict:
    return {
        "document_name": "sample_conflicting_circulars.pdf",
        "page_number": page_number,
        "text": (
            f"SAMPLE CONFLICTING DEMONSTRATION CIRCULAR - {circular}. "
            f"Minimum attendance requirement: {percentage}%."
        ),
    }


def test_conflicting_circulars_are_routed_to_human_approval(monkeypatch):
    stored = {}

    monkeypatch.setattr(database, "get_enquiry", lambda enquiry_id: None)
    monkeypatch.setattr(
        database,
        "create_enquiry",
        lambda state: stored.update(state) or state["enquiry_id"],
    )

    result = review_conflict(
        "What is the minimum attendance required?",
        [_passage("A", 75, 2), _passage("B", 85, 3)],
    )

    assert result["conflict_detected"] is True
    assert "75%" in result["specialist_findings"]
    assert "85%" in result["specialist_findings"]
    assert "unresolved contradiction" in result["reviewer_findings"].lower()
    assert result["approval_enquiry_id"] == "sample-attendance-conflict-review"
    assert stored["human_approval_status"] == "pending_approval"
    assert stored["final_response"] is None


def test_same_requirement_does_not_create_approval_case(monkeypatch):
    monkeypatch.setattr(
        database,
        "create_enquiry",
        lambda state: (_ for _ in ()).throw(AssertionError("not a conflict")),
    )

    result = review_conflict(
        "What is the minimum attendance required?",
        [_passage("A", 75, 2), _passage("B", 75, 3)],
    )

    assert result["conflict_detected"] is False
    assert "approval_enquiry_id" not in result
