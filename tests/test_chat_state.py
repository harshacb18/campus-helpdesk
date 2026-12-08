from frontend.chat_state import take_pending_message


def test_submitted_question_is_appended_once():
    messages = []

    pending = take_pending_message(messages, "  attendance criteria  ")

    assert pending is messages[0]
    assert messages == [{
        "role": "user",
        "content": "attendance criteria",
        "category": "",
        "processed": True,
    }]
    assert take_pending_message(messages) is None


def test_existing_overview_question_is_processed_without_copying():
    messages = [{"role": "user", "content": "library hours", "category": ""}]

    pending = take_pending_message(messages)

    assert pending is messages[0]
    assert len(messages) == 1
    assert messages[0]["processed"] is True
    assert take_pending_message(messages) is None
