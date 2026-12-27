import json
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"


def test_every_invoice_has_one_valid_expected_decision():
    expected = json.loads((DATA / "expected.json").read_text())
    assert set(expected) == {path.stem for path in (DATA / "invoices").glob("*.txt")}
    assert set(expected.values()) <= {"PAY", "HUMAN", "REJECT"}
