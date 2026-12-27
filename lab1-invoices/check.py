"""Compares each version's decisions with the correct ones. No changes needed here."""

import json
from pathlib import Path

HERE = Path(__file__).parent
expected = json.loads((HERE / "data/expected.json").read_text())

for version in ("workflow", "agent"):
    path = HERE / f"results_{version}.json"
    if not path.exists():
        print(f"\n{version}: not run yet")
        continue
    run = json.loads(path.read_text())
    print(f"\n{version.upper()}")
    correct = 0
    for name, want in expected.items():
        item = run["results"].get(name)
        got = item["decision"] if item else "MISSING"
        correct += got == want
        mark = "ok   " if got == want else "WRONG"
        reason = item["reason"][:70] if item else ""
        print(f"  {mark} {name}  expected {want:<6}  got {got:<7}  {reason}")
    print(
        f"  {correct}/{len(expected)} correct | {run['calls']} Claude calls | "
        f"{run['seconds']} s | ${run['cost_usd']:.4f} at list price"
    )
