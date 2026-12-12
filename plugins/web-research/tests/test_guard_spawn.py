import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "guard_spawn.py"
TARGET = "web-research:researcher"


def run(stdin: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT)], input=stdin, capture_output=True, text=True
    )


def event(agent_type, tool_input, tool_name="Agent"):
    e = {"hook_event_name": "PreToolUse", "tool_name": tool_name, "tool_input": tool_input}
    if agent_type is not None:
        e["agent_type"] = agent_type
    return json.dumps(e)


def is_deny(proc) -> bool:
    if not proc.stdout.strip():
        return False
    return json.loads(proc.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


@pytest.mark.parametrize("caller", ["researcher", TARGET])
@pytest.mark.parametrize("tool_name", ["Agent", "Task"])
def test_researcher_may_spawn_plugin_researcher(caller, tool_name):
    proc = run(event(caller, {"subagent_type": TARGET, "prompt": "q"}, tool_name))
    assert proc.returncode == 0 and not is_deny(proc)


@pytest.mark.parametrize("target", ["researcher", "general-purpose", "Explore", "fork", "", None])
def test_researcher_cannot_spawn_other_types(target):
    tool_input = {"prompt": "q"} if target is None else {"subagent_type": target}
    proc = run(event(TARGET, tool_input))
    assert proc.returncode == 0 and is_deny(proc)


@pytest.mark.parametrize(
    "extra",
    [{"run_in_background": True}, {"model": "opus"}, {"isolation": "worktree"}],
)
def test_researcher_spawn_overrides_denied(extra):
    proc = run(event(TARGET, {"subagent_type": TARGET, **extra}))
    assert proc.returncode == 0 and is_deny(proc)


def test_researcher_non_dict_tool_input_denied():
    proc = run(event(TARGET, "not a dict"))
    assert proc.returncode == 0 and is_deny(proc)


@pytest.mark.parametrize("caller", [None, "Explore", "general-purpose"])
def test_non_researcher_callers_untouched(caller):
    proc = run(event(caller, {"subagent_type": "general-purpose", "run_in_background": True}))
    assert proc.returncode == 0 and proc.stdout == ""


@pytest.mark.parametrize("bad", ["not json", "[]", ""])
def test_unreadable_input_fails_closed(bad):
    assert run(bad).returncode == 2


def test_hooks_json_wires_the_guard():
    hooks = json.loads((SCRIPT.parents[1] / "hooks" / "hooks.json").read_text())
    entry = hooks["hooks"]["PreToolUse"][0]
    assert set(entry["matcher"].split("|")) == {"Agent", "Task"}
    assert entry["hooks"][0]["args"] == ["${CLAUDE_PLUGIN_ROOT}/scripts/guard_spawn.py"]
