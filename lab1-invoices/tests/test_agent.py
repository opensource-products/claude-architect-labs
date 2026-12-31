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


@pytest.mark.parametrize(
    ("number", "po", "total", "paid"),
    [
        ("CN-0093", "PO-102", 8400, []),
        ("EG-1204", "PO-103", 980, []),
        ("AC-7781", "PO-100", 450, ["AC-7781"]),
    ],
)
def test_pay_action_refuses_payments_that_break_policy(monkeypatch, number, po, total, paid):
    fields = {"invoice_number": number, "po_number": po, "total": total, "currency": "USD"}
    monkeypatch.setattr(agent, "extract", lambda path: fields)
    agent.payments.extend(paid)
    message, final = agent.run_action("pay", number, "any")
    assert final is None
    assert "refused" in message
    assert agent.payments == paid


def test_pay_action_pays_a_valid_invoice(monkeypatch):
    fields = {"invoice_number": "AC-7781", "po_number": "PO-100", "total": 450, "currency": "USD"}
    monkeypatch.setattr(agent, "extract", lambda path: fields)
    assert agent.run_action("pay", "AC-7781", "inv-001")[1] == "PAY"
    assert agent.payments == ["AC-7781"]
