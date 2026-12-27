import json

import pytest
import workflow

# These fail in the starter code on purpose. Remove the marker once you fix the lab.
exercise = pytest.mark.xfail(reason="Lab 1 exercise: not fixed yet", strict=False)


def invoice(number="AC-7781", po="PO-100", total="450.00"):
    return {"invoice_number": number, "po_number": po, "total": total, "currency": "USD"}


def test_pays_when_the_order_matches():
    assert workflow.decide(invoice(), [])[0] == "PAY"


def test_unknown_order_goes_to_a_human():
    assert workflow.decide(invoice(po="PO-999"), [])[0] == "HUMAN"


def test_mismatched_total_goes_to_a_human():
    assert workflow.decide(invoice(total="451.00"), [])[0] == "HUMAN"


@exercise
def test_total_above_the_limit_goes_to_a_human():
    assert workflow.decide(invoice("CN-0093", "PO-102", "8400.00"), [])[0] == "HUMAN"


@exercise
def test_already_paid_invoice_is_rejected():
    assert workflow.decide(invoice(), ["AC-7781"])[0] == "REJECT"


@exercise
def test_no_invoice_disappears_when_claude_fails(monkeypatch, tmp_path):
    folder = tmp_path / "data" / "invoices"
    folder.mkdir(parents=True)
    (folder / "inv-001.txt").write_text("unreadable")

    def failing_call(*args, **kwargs):
        raise RuntimeError("Claude is unavailable")

    monkeypatch.setattr(workflow, "HERE", tmp_path)
    monkeypatch.setattr(workflow, "ask_claude", failing_call)
    workflow.main()
    saved = json.loads((tmp_path / "results_workflow.json").read_text())
    assert saved["results"]["inv-001"]["decision"] == "HUMAN"
