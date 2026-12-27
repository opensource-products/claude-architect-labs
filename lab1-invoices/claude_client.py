"""Calls Claude through Claude Code, so no API key is needed. No changes needed here."""

import json
import subprocess
import tempfile
import threading

_lock = threading.Lock()
stats = {"calls": 0, "cost_usd": 0.0}


def ask_claude(system, prompt, model="haiku"):
    """Send one prompt and return Claude's text reply."""
    cmd = [
        "claude",
        "-p",
        "--model",
        model,
        "--output-format",
        "json",
        "--system-prompt",
        system,
        "--tools",
        "",
        "--setting-sources",
        "",
        "--strict-mcp-config",
        "--no-session-persistence",
    ]
    done = subprocess.run(
        cmd, input=prompt, capture_output=True, text=True, timeout=90, cwd=tempfile.gettempdir()
    )
    if done.returncode != 0:
        raise RuntimeError(f"Claude call failed: {(done.stderr or done.stdout)[:300]}")
    reply = json.loads(done.stdout)
    if reply.get("is_error"):
        raise RuntimeError(f"Claude call failed: {reply.get('result')}")
    with _lock:
        stats["calls"] += 1
        stats["cost_usd"] += reply.get("total_cost_usd", 0)
    return reply["result"]


def parse_json(text):
    """Read the JSON object in a reply, ignoring any text around it."""
    return json.loads(text[text.index("{") : text.rindex("}") + 1])
