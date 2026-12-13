# web-research

Two subagents (Claude Code and Claude chat) for web research that return one JSON result format (`schemas/output.schema.json`), where every claim carries its sources:

- `researcher` answers one focused question: it searches with Exa, reads pages (agent-browser as fallback for JavaScript-heavy pages, Claude Code only), and cannot spawn agents.
- `research-lead` takes a broad question, scopes it, splits it into up to 4 independent sub-questions, runs researchers (or sub-leads, at depth 2) in parallel and merges their results. A hook stops it spawning any other agent type.

The `research` skill tells the main agent when to do a single lookup, orchestrate researchers itself, or delegate to a lead, and whether to run it in the background.

Prerequisites: the claude.ai Exa connector with a claude.ai login in Claude Code, `agent-browser` installed (`npm i -g agent-browser && agent-browser install --with-deps`), and `python3` on PATH. See the repository README.

Also runs in Claude chat, installed as a packaged plugin (package `plugins/web-research` and install it from the chat). In chat the Exa connector is named `mcp__Exa__*` and there is no agent-browser, so the browser fallback is skipped. The chat copy doesn't update from GitHub: repackage after each change.
