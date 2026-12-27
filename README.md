# claude-architect-labs
Hands-on labs for designing production-grade Claude solutions: workflows vs agents, orchestration, RAG, MCP, evaluation, and security. Built while preparing for the CCAR-P exam


Unofficial study project, not affiliated with Anthropic.

## Labs

- [Lab 1: invoice processing, workflow vs agent](lab1-invoices/README.md)

## Run the checks locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pytest
```

The tests never call Claude. Tests marked `xfail` cover the deliberate bugs in a lab's
starter code. Remove the marker after you fix the lab, so the test protects your fix.
