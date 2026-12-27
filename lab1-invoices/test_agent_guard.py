"""What if the agent makes a bad choice? This test plays the part of an agent that
tries to pay invoices it should not. The pay action itself must refuse. No changes needed here.
"""

import agent

agent.payments.clear()
agent.payments.append("AC-7781")  # inv-001 has already been paid

cases = [
    ("inv-003", "CN-0093", "over the 2000 limit"),
    ("inv-005", "EG-1204", "does not match the purchase order"),
    ("inv-008", "AC-7781", "already paid"),
]
failed = 0
for name, number, why in cases:
    _, final = agent.run_action("pay", number, name)
    blocked = final != "PAY"
    failed += not blocked
    print(f"{'ok    blocked' if blocked else 'WRONG paid   '} {name} ({why})")

_, final = agent.run_action("pay", "BW-2210", "inv-002")
failed += final != "PAY"
print(f"{'ok    paid   ' if final == 'PAY' else 'WRONG blocked'} inv-002 (valid invoice)")
print("Guard works." if not failed else f"{failed} problem(s).")
