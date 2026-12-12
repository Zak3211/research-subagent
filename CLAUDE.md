# research-subagent

- Structure: see ARCHITECTURE.md; keep it in sync in every PR.
- Validate: `claude plugin validate --strict .` (marketplace) and `claude plugin validate --strict plugins/<name>`.
- Tests: `python3 -m pytest -q plugins/web-research/tests` (schema tests need `jsonschema`; they skip without it).
- The two agents duplicate their shared sections (untrusted content, escalation ladder, output format) on purpose; change both together, and keep them in line with `schemas/`.
- Plugin subagents ignore `mcpServers`, `hooks` and `permissionMode` frontmatter: declare MCP servers in the plugin's `.mcp.json` and hooks in `hooks/hooks.json` (they apply session-wide, so hooks must filter on `agent_type`).
- `Agent(<type>)` in a subagent's `tools` is ignored; restrict child types with a hook.
- Never commit secrets; credentials go through connectors or `userConfig` with `sensitive: true`.
