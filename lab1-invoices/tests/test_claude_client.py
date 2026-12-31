import json
import subprocess

import claude_client
import pytest


def fake_run(monkeypatch, stdout="", returncode=0, stderr=""):
    done = subprocess.CompletedProcess([], returncode, stdout, stderr)
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: done)


def test_parse_json_ignores_text_around_the_object():
    assert claude_client.parse_json('Here it is:\n```json\n{"total": 450}\n```') == {"total": 450}


def test_parse_json_rejects_a_reply_without_json():
    with pytest.raises(ValueError):
        claude_client.parse_json("I could not read this invoice.")


def test_ask_claude_returns_the_reply_and_counts_the_call(monkeypatch):
    monkeypatch.setattr(claude_client, "stats", {"calls": 0, "cost_usd": 0.0})
    fake_run(monkeypatch, json.dumps({"result": "ok", "is_error": False, "total_cost_usd": 0.5}))
    assert claude_client.ask_claude("system", "prompt") == "ok"
    assert claude_client.stats == {"calls": 1, "cost_usd": 0.5}


def test_ask_claude_raises_when_the_command_fails(monkeypatch):
    fake_run(monkeypatch, returncode=1, stderr="login expired")
    with pytest.raises(RuntimeError, match="login expired"):
        claude_client.ask_claude("system", "prompt")


def test_ask_claude_raises_when_claude_reports_an_error(monkeypatch):
    fake_run(monkeypatch, json.dumps({"result": "overloaded", "is_error": True}))
    with pytest.raises(RuntimeError, match="overloaded"):
        claude_client.ask_claude("system", "prompt")


def test_ask_claude_shows_the_reason_when_a_failed_command_returns_json(monkeypatch):
    fake_run(monkeypatch, json.dumps({"result": "login expired", "is_error": True}), returncode=1)
    with pytest.raises(RuntimeError, match="failed: login expired"):
        claude_client.ask_claude("system", "prompt")
