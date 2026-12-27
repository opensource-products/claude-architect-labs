import subprocess

import pytest


@pytest.fixture(autouse=True)
def no_real_claude_calls(monkeypatch):
    """Tests must be free and repeatable, so a real Claude call is an error."""

    def blocked(*args, **kwargs):
        raise AssertionError("A test tried to call Claude for real")

    monkeypatch.setattr(subprocess, "run", blocked)
