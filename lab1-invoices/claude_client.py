"""Calls Claude through Claude Code, so no API key is needed. No changes needed here."""

import json
import subprocess
import sys
import tempfile
import threading

_lock = threading.Lock()
stats = {"calls": 0, "cost_usd": 0.0}


def fail(message):
    """Show the reason on screen, even if the caller hides the error."""
    print(f"CLAUDE ERROR: {message[:500]}", file=sys.stderr)
    raise RuntimeError(f"Claude call failed: {message[:500]}")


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
    try:
        reply = json.loads(done.stdout)
    except ValueError:
        fail(done.stderr or done.stdout or "no output")
    if done.returncode != 0 or reply.get("is_error"):
        fail(reply.get("result") or done.stderr)
    with _lock:
        stats["calls"] += 1
        stats["cost_usd"] += reply.get("total_cost_usd", 0)
    return reply["result"]


def parse_json(text):
    """Read the JSON object in a reply, ignoring any text around it."""
    return json.loads(text[text.index("{") : text.rindex("}") + 1])
