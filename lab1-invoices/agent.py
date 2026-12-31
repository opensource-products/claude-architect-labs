"""Version B: an agent. Claude chooses the next action until it finishes.

The policy is in the prompt, and code checks it again before any payment.
"""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from claude_client import ask_claude, parse_json, stats
from workflow import decide, extract

HERE = Path(__file__).parent
ORDERS = json.loads((HERE / "data/purchase_orders.json").read_text())
MAX_TURNS = 8
payments = []

SYSTEM = """You are an invoice agent. Handle one invoice using one action at a time.
Reply with only one JSON object: {"action": "...", "input": "..."}

Actions:
- read_invoice: input is the invoice file name
- lookup_order: input is a purchase order number
- list_payments: input is ""
- pay: input is the invoice number. This pays immediately and ends the task
- send_to_human: input is the reason. Ends the task
- reject: input is the reason. Ends the task

Policy:
- Pay only if the purchase order exists and the total matches it.
- Totals above 2000 need a human.
- Reject an invoice number that has already been paid.
- Send anything unclear or mismatched to a human."""


def run_action(action, value, name):
    """Run one action. Returns (observation, final decision or None)."""
    if action == "read_invoice":
        return (HERE / f"data/invoices/{name}.txt").read_text(), None
    if action == "lookup_order":
        return json.dumps(ORDERS.get(value, "not found")), None
    if action == "list_payments":
        return json.dumps(payments), None
    if action == "pay":
        # Code has the final say on money, whatever Claude chose.
        fields = extract(HERE / f"data/invoices/{name}.txt")
        decision, reason = decide(fields, payments)
        if decision != "PAY":
            return f"payment refused: {reason}", None
        payments.append(fields["invoice_number"])
        return "paid", "PAY"
    if action == "send_to_human":
        return "sent", "HUMAN"
    if action == "reject":
        return "rejected", "REJECT"
    return f"unknown action: {action}", None


def handle(name):
    history, trace = f"Handle the invoice {name}.", []
    for _ in range(MAX_TURNS):
        try:
            step = parse_json(ask_claude(SYSTEM, history))
            action, value = step["action"], step.get("input", "")
        except (ValueError, KeyError) as error:
            history += f"\n\nYour last reply was not valid: {error}. Reply with one JSON object."
            trace.append("invalid reply")
            continue
        observation, final = run_action(action, value, name)
        trace.append(f"{action}({value})")
        if final:
            return {"decision": final, "reason": str(value), "trace": trace}
        history += f"\n\nYou chose: {json.dumps(step)}\nResult: {observation}\nNext action?"
    return {"decision": "HUMAN", "reason": "turn limit reached", "trace": trace}


def main():
    start = time.time()
    names = sorted(p.stem for p in (HERE / "data/invoices").glob("*.txt"))
    results = {}
    # Two batches of four, so later invoices can see earlier payments.
    for i in range(0, len(names), 4):
        batch = names[i : i + 4]
        with ThreadPoolExecutor(4) as pool:
            results.update(zip(batch, pool.map(handle, batch), strict=True))

    print(f"Finished. {len(results)} invoices processed.")
    (HERE / "results_agent.json").write_text(
        json.dumps(
            {"results": results, "seconds": round(time.time() - start, 1), **stats}, indent=2
        )
    )


if __name__ == "__main__":
    main()
