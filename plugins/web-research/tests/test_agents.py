"""Parity checks between the two agent definitions (CLAUDE.md: change them together)."""

from pathlib import Path

import pytest

AGENTS = Path(__file__).resolve().parent.parent / "agents"
FILES = ["researcher.md", "research-lead.md"]

REQUIRED_TOOLS = [
    "mcp__claude_ai_Exa__web_search_exa",
    "mcp__claude_ai_Exa__web_fetch_exa",
    "mcp__Exa__web_search_exa",
    "mcp__Exa__web_fetch_exa",
    "ToolSearch",
    "SubagentHandback",
    "mcp__plugin_web-research_agent-browser__*",
    "mcp__remote-devices__agent-browser__*",
]


def frontmatter_tools(text: str) -> list[str]:
    head = text.split("---")[1]
    return [line.strip()[2:].strip() for line in head.splitlines() if line.strip().startswith("- ")]


@pytest.mark.parametrize("name", FILES)
def test_required_tools_present(name):
    tools = frontmatter_tools((AGENTS / name).read_text())
    for tool in REQUIRED_TOOLS:
        assert tool in tools, f"{name} lacks {tool}"


def test_only_lead_can_spawn():
    assert "Agent" not in frontmatter_tools((AGENTS / "researcher.md").read_text())
    assert "Agent" in frontmatter_tools((AGENTS / "research-lead.md").read_text())


@pytest.mark.parametrize("name", FILES)
def test_shared_rules_present(name):
    text = (AGENTS / name).read_text()
    assert "`no browser`" in text
    assert "SubagentHandback" in text.split("---", 2)[2]
    assert "highlight" in text and "`inferred`" in text
