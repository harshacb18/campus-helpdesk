def take_pending_message(
    messages: list[dict],
    submitted_question: str = "",
) -> dict | None:
    question = submitted_question.strip()
    if question:
        message = {
            "role": "user",
            "content": question,
            "category": "",
            "processed": True,
        }
        messages.append(message)
        return message

    for message in reversed(messages):
        if message.get("role") == "user" and not message.get("processed", False):
            message["processed"] = True
            return message
    return None
