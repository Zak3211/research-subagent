#!/usr/bin/env python3
"""PreToolUse guard: constrain what web-research agents may spawn.

Claude Code ignores `Agent(<type>)` restrictions in subagent definitions, so an
agent that lists `Agent` could otherwise spawn any agent type (e.g. a
general-purpose agent with Bash and Write) -- the path a prompt-injected page
would use.

- researcher (leaf): has no Agent tool; any spawn attempt is denied anyway.
- research-lead: may spawn only web-research:researcher or
  web-research:research-lead, in the foreground, with no model or isolation override.
- anyone else: no decision.

Input: hook JSON on stdin. Output: nothing (no decision) or a JSON deny decision.
Any failure exits 2 (blocking), so the guard fails closed.
"""

from __future__ import annotations

import json
import sys

LEAF_TYPES = frozenset({"researcher", "web-research:researcher"})
LEAD_TYPES = frozenset({"research-lead", "web-research:research-lead"})
ALLOWED_TARGETS = frozenset({"web-research:researcher", "web-research:research-lead"})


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
    caller = event.get("agent_type")
    if caller in LEAF_TYPES:
        return deny("researcher leaves may not spawn agents")
    if caller not in LEAD_TYPES:
        return None
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return deny("unreadable Agent call input")
    target = tool_input.get("subagent_type")
    if target not in ALLOWED_TARGETS:
        allowed = sorted(ALLOWED_TARGETS)
        return deny(f"research-lead may only spawn {allowed}, not {target!r}")
    if tool_input.get("run_in_background"):
        return deny("children must run in the foreground")
    if tool_input.get("model"):
        return deny("children may not override the model")
    if tool_input.get("isolation"):
        return deny("children may not request isolation")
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
