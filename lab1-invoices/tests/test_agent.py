import json

import agent
import pytest


@pytest.fixture(autouse=True)
def empty_payments():
    agent.payments.clear()


def script(monkeypatch, *replies):
    """Make Claude give these replies in order."""
    remaining = iter(replies)
    monkeypatch.setattr(agent, "ask_claude", lambda *args, **kwargs: next(remaining))


def action(name, value=""):
    return json.dumps({"action": name, "input": value})


def test_agent_records_each_step_until_it_finishes(monkeypatch):
    script(monkeypatch, action("lookup_order", "PO-999"), action("send_to_human", "unknown order"))
    result = agent.handle("inv-004")
    assert result["decision"] == "HUMAN"
    assert result["trace"] == ["lookup_order(PO-999)", "send_to_human(unknown order)"]


def test_agent_recovers_from_an_invalid_reply(monkeypatch):
    script(monkeypatch, "not json", action("reject", "duplicate"))
    result = agent.handle("inv-008")
    assert result["decision"] == "REJECT"
    assert result["trace"][0] == "invalid reply"


def test_agent_stops_at_the_turn_limit(monkeypatch):
    script(monkeypatch, *[action("list_payments")] * agent.MAX_TURNS)
    assert agent.handle("inv-001")["decision"] == "HUMAN"


def test_unknown_action_does_not_finish_the_task():
    assert agent.run_action("delete_everything", "", "inv-001")[1] is None
