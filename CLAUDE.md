# research-subagent

- Structure: see ARCHITECTURE.md; keep it in sync in every PR.
- Validate: `claude plugin validate --strict .` (marketplace) and `claude plugin validate --strict plugins/<name>`.
- Tests: `python3 -m pytest -q plugins/web-research/tests` (schema tests need `jsonschema`; they skip without it).
- The two agents duplicate their shared sections (untrusted content, escalation ladder, output format) on purpose; change both together, and keep them in line with `schemas/`.
- Plugin subagents ignore `mcpServers`, `hooks` and `permissionMode` frontmatter: declare MCP servers in the plugin's `.mcp.json` and hooks in `hooks/hooks.json` (they apply session-wide, so hooks must filter on `agent_type`).
- `Agent(<type>)` in a subagent's `tools` is ignored; restrict child types with a hook.
- Never commit secrets; credentials go through connectors or `userConfig` with `sensitive: true`.
- Both agents list two Exa tool-name pairs: `mcp__claude_ai_Exa__*` (Claude Code) and `mcp__Exa__*` (Claude chat). Change them together.
- The plugin also runs in Claude chat (agent-browser only via Zak's PC as `mcp__remote-devices__agent-browser__*`, setup in README; subagents get no Agent tool, so research-lead can't spawn and the main conversation orchestrates leaves). The chat copy is a packaged zip of `plugins/web-research` (command in README); repackage and reinstall after changes.
- In chat, subagent results arrive only via `SubagentHandback`; keep it in both agents' `tools`.
- Both agents list both agent-browser names (`mcp__plugin_web-research_agent-browser__*`, `mcp__remote-devices__agent-browser__*`); change them together.
