# Architecture

A Claude Code plugin marketplace (`research-subagent`). One plugin so far.

## Layout

```
.claude-plugin/marketplace.json        marketplace manifest; lists plugins/* by relative path
plugins/web-research/
  .claude-plugin/plugin.json           plugin manifest (name, version, metadata)
  .mcp.json                            agent-browser MCP server (stdio: `agent-browser mcp`)
  agents/researcher.md                 the researcher subagent (model, tools, protocol, I/O schema)
  skills/research/SKILL.md             main-agent routing policy for delegating research
  hooks/hooks.json                     PreToolUse(Agent|Task) -> scripts/guard_spawn.py
  scripts/guard_spawn.py               spawn guard
  tests/test_guard_spawn.py            pytest for the guard
```

## web-research

### Components

| Component | Visible to | Role |
|---|---|---|
| `researcher` agent | main agent, other researchers | Answers one question; may recurse |
| `research` skill | main agent | Chooses pattern (lookup / self-orchestrate / tree), depth, budget, fg/bg |
| agent-browser MCP | whole session | Browser fallback for JS-heavy pages |
| Exa | whole session (claude.ai connector, not shipped here) | Search and fetch |
| spawn guard hook | whole session; acts only when `agent_type` is researcher | Blocks researcher -> non-researcher spawns |

### Researcher input

```yaml
question: str
purpose: str?
remaining_depth: int     # default 0; children get remaining_depth - 1
budget: {max_agents: int, max_sources: int}   # max_agents excludes the node itself
exclude: [str]
```

### Researcher output

```yaml
question: str
status: answered | partial
answer: str
claims: [{claim, support: direct|inferred, sources: [{url, title, published?, excerpt}]}]
conflicts: [{claim, source_a, source_b}]
confidence: high | medium | low
explored_subquestions: [{question, status, confidence}]
proposed_subquestions: [str]
gaps: [str]
fetch_failures: [{url, reason}]
budget_used: {agents: int, sources: int}
```

### guard_spawn.py

- `decide(event: dict) -> dict | None`: when `event.agent_type` is a researcher, deny unless `tool_input.subagent_type == "web-research:researcher"` with no `run_in_background`, `model` or `isolation`; for any other caller, `None`.
- `main() -> int`: reads hook JSON from stdin; any exception exits 2 (fail closed); prints the decision JSON if any.

### Data flow

main agent -(loads `research` skill)-> researcher(depth d) -> [up to 4 researchers(depth d-1)] -> ... ; each node: Exa search -> Exa fetch -> agent-browser fallback; results flow up as YAML, claims and sources passed through unchanged.

### Enforcement

| Limit | Enforced by |
|---|---|
| Depth | `remaining_depth` (prompt) + `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (hard, default 3) |
| Child type (`web-research:researcher` only), foreground, no model/isolation override | spawn guard hook (hard) |
| Fan-out <= 4, agents per tree <= 20, sources | prompt and budget splitting (soft) |
| No Bash, Write or Edit | `tools` allowlist (hard) |
| Browser limited to http(s) pages, no screenshots/eval/state | prompt only (soft): agent-browser tools are allowed by wildcard until real tool names are verified |
