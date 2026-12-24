"""Unit tests for agent intent routing."""

from apps.assistant.agent.intent import AgentRoute, classify_intent


def test_classify_sla_question_as_rag() -> None:
    intent = classify_intent("What is the SLA for critical tickets?")
    assert intent.route == AgentRoute.RAG


def test_classify_ticket_status_as_read() -> None:
    intent = classify_intent("What is the status of ticket #42?")
    assert intent.route == AgentRoute.TICKET_READ
    assert intent.ticket_id == 42


def test_classify_create_ticket_as_write() -> None:
    intent = classify_intent('Create a ticket titled "Login issue" with high priority')
    assert intent.route == AgentRoute.TICKET_WRITE
    assert intent.write_tool == "create_ticket"
    assert intent.write_args is not None
    assert "Login issue" in intent.write_args["title"]


def test_create_ticket_description_not_full_command() -> None:
    message = (
        'Create a ticket with title "Need TTN VPN" with a priority of Medium, '
        'and description - "For accessing TTN applications, I need TTN VPN" Thanks!'
    )
    intent = classify_intent(message)
    assert intent.write_args is not None
    assert intent.write_args["title"] == "Need TTN VPN"
    assert "Create a ticket" not in intent.write_args["description"]
    assert "TTN VPN" in intent.write_args["description"]


def test_classify_close_ticket_as_write() -> None:
    intent = classify_intent("Please close ticket #7")
    assert intent.route == AgentRoute.TICKET_WRITE
    assert intent.write_tool == "update_ticket_status"
    assert intent.write_args == {"ticket_id": 7, "status": "closed"}
