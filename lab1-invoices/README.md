# Lab 1: invoice processing, workflow vs agent

Time: about 2 hours. No API key needed; it uses your Claude Code account and its usage limits.
Everything is simulated. No real payments are made.

> **Status: solved.** The code here includes the fixes. To do the exercise yourself, start from
> the original version in commit `0b28073`.

## Business problem

Finance receives supplier invoices. Company policy:

1. Pay only if the purchase order exists and the total matches it.
2. Totals above 2,000 (in the invoice currency) need a human.
3. Reject an invoice number that has already been paid.
4. Anything unclear goes to a human. No invoice may disappear.

## Files

| File | Purpose | Edit? |
|---|---|---|
| `workflow.py` | Version A: code controls the steps | Yes, Part 1 |
| `agent.py` | Version B: Claude chooses the steps | Yes, Part 3 |
| `check.py` | Compares decisions with the correct ones | No |
| `test_agent_guard.py` | Tests what happens if the agent chooses badly | No |
| `claude_client.py` | Calls Claude | No |
| `data/` | Invoices, purchase orders, correct answers | No |

## Part 1: fix the workflow

Run `python3 workflow.py`, then `python3 check.py`. For each WRONG line, write down
which policy rule was broken and whether the fault is in Claude's step or in the code.
Then fix `workflow.py` until it scores 8/8. Do not hard-code invoice names.

## Part 2: compare with the agent

Run `python3 agent.py`, then `python3 check.py`. Compare correct decisions, Claude calls,
seconds and cost. Open `results_agent.json` and read the `trace` for inv-001 and inv-006.

## Part 3: find the hidden risk

Run `python3 test_agent_guard.py`. Then change the `pay` action in `agent.py` so that
code refuses a payment that breaks policy, whatever Claude chose.

## Part 4: decide

In 2-3 sentences: which version would you give the finance director, and why?
