#!/usr/bin/env python3
"""PreToolUse guard: constrain what a researcher subagent may spawn.

Claude Code ignores `Agent(<type>)` restrictions in subagent definitions, so a
researcher that lists `Agent` could otherwise spawn any agent type (e.g. a
general-purpose agent with Bash and Write) -- the path a prompt-injected page
would use. When the caller is a researcher, a spawn is allowed only if it targets
the plugin's researcher, runs in the foreground, and doesn't override the model
or ask for worktree isolation. Calls from anyone else get no decision.

Input: hook JSON on stdin. Output: nothing (no decision) or a JSON deny decision.
Any failure exits 2 (blocking), so the guard fails closed.
"""

from __future__ import annotations

import json
import sys

CALLER_TYPES = frozenset({"researcher", "web-research:researcher"})
TARGET_TYPE = "web-research:researcher"


def deny(reason: str) -> dict:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"web-research guard: {reason}",
        }
    }


def decide(event: dict) -> dict | None:
    """Return a deny decision, or None for no decision."""
    if event.get("agent_type") not in CALLER_TYPES:
        return None
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return deny("unreadable Agent call input")
    target = tool_input.get("subagent_type")
    if target != TARGET_TYPE:
        return deny(f"researcher may only spawn {TARGET_TYPE!r}, not {target!r}")
    if tool_input.get("run_in_background"):
        return deny("researcher children must run in the foreground")
    if tool_input.get("model"):
        return deny("researcher children may not override the model")
    if tool_input.get("isolation"):
        return deny("researcher children may not request isolation")
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            raise ValueError("hook input is not a JSON object")
        decision = decide(event)
        if decision is not None:
            json.dump(decision, sys.stdout)
        return 0
    except Exception as err:  # fail closed on anything unexpected
        print(f"guard_spawn: {err!r}; blocking", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
