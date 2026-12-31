"""Version A: a workflow. Code controls every step. Claude only reads the invoice."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from claude_client import ask_claude, parse_json, stats

HERE = Path(__file__).parent
ORDERS = json.loads((HERE / "data/purchase_orders.json").read_text())

APPROVAL_LIMIT = 2000

EXTRACT_PROMPT = """You read invoices.
Return only JSON with these keys: invoice_number, po_number, total, currency."""


def extract(path):
    """Step 1: Claude turns the invoice text into fields."""
    return parse_json(ask_claude(EXTRACT_PROMPT, path.read_text()))


def decide(fields, paid_invoices):
    """Step 2: plain code applies company policy. Returns (decision, reason)."""
    if fields["invoice_number"] in paid_invoices:
        return "REJECT", "invoice already paid"
    total = float(fields["total"])
    order = ORDERS.get(fields["po_number"])
    if order is None:
        return "HUMAN", "unknown purchase order"
    if total != order["amount"]:
        return "HUMAN", "total does not match the purchase order"
    if total > APPROVAL_LIMIT:
        return "HUMAN", "total is above the approval limit"
    return "PAY", "matches the purchase order"


def main():
    start = time.time()
    paths = sorted((HERE / "data/invoices").glob("*.txt"))
    results, paid_invoices = {}, []

    # Reading is independent per invoice, so it runs in parallel.
    with ThreadPoolExecutor(4) as pool:
        jobs = {path.stem: pool.submit(extract, path) for path in paths}

    # Deciding runs in order, because one payment can affect the next decision.
    for name, job in jobs.items():
        try:
            fields = job.result()
            decision, reason = decide(fields, paid_invoices)
            if decision == "PAY":
                paid_invoices.append(fields["invoice_number"])
            results[name] = {"decision": decision, "reason": reason, "fields": fields}
        except Exception as error:
            # Never lose an invoice: a person handles anything we could not process.
            results[name] = {"decision": "HUMAN", "reason": f"could not process: {error}"}

    print(f"Finished. {len(paths)} invoices processed.")
    (HERE / "results_workflow.json").write_text(
        json.dumps(
            {"results": results, "seconds": round(time.time() - start, 1), **stats}, indent=2
        )
    )


if __name__ == "__main__":
    main()
