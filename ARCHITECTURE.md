# Architecture

A Claude Code plugin marketplace (`research-subagent`). One plugin so far; it is also installed in Claude chat as a packaged plugin.

## Layout

```
.claude-plugin/marketplace.json        marketplace manifest; lists plugins/* by relative path
plugins/web-research/
  .claude-plugin/plugin.json           plugin manifest (name, version, metadata)
  .mcp.json                            agent-browser MCP server (stdio: `agent-browser mcp`)
  agents/researcher.md                 leaf: answers one question; no Agent tool
  agents/research-lead.md              orchestrator: scopes, splits, spawns, merges
  schemas/input.schema.json            request contract (JSON Schema 2020-12)
  schemas/output.schema.json           result contract, shared by both agents
  skills/research/SKILL.md             main-agent routing policy for delegating research
  hooks/hooks.json                     PreToolUse(Agent|Task) -> scripts/guard_spawn.py
  scripts/guard_spawn.py               spawn guard
  tests/test_guard_spawn.py            guard tests
  tests/test_schemas.py                schema tests (+ tests/fixtures/output_valid.json)
  tests/test_agents.py                 agent frontmatter/prompt parity tests
```

## web-research

### Components

| Component | Tools | Role |
|---|---|---|
| `researcher` (leaf) | `mcp__claude_ai_Exa__web_{search,fetch}_exa` (Claude Code), `mcp__Exa__web_{search,fetch}_exa` (Claude chat), `mcp__plugin_web-research_agent-browser__*` (Code) or `mcp__remote-devices__agent-browser__*` (chat, via Zak's PC) (optional), ToolSearch, `SubagentHandback` (chat only: delivers the result) | Answers one focused question |
| `research-lead` | same + `Agent` | Scopes a broad question, spawns <= 4 children, merges |
| `research` skill | n/a | Main agent: lookup / self-orchestrate / tree, depth, budget, fg/bg |
| agent-browser MCP | n/a | Browser fallback for JS-heavy pages; visible session-wide. Claude Code: this plugin's `.mcp.json`. Claude chat: a Claude desktop local MCP server on Zak's Windows PC (`mcp__remote-devices__agent-browser__*`), only while the PC is online; otherwise pages go to `fetch_failures` as `no browser`. Setup in the root README |
| Exa | n/a | claude.ai connector, not shipped here; visible session-wide. Named `claude.ai Exa` (`mcp__claude_ai_Exa__*`) in Claude Code and `Exa` (`mcp__Exa__*`) in Claude chat. Not surfaced by the VS Code extension at present: use the CLI |
| spawn guard hook | n/a | Session-wide; acts only when `agent_type` is a web-research agent |

### Interfaces

Input (`schemas/input.schema.json`):

```json
{"question": "str", "purpose": "str?", "remaining_depth": "1|2 (lead only)",
 "budget": {"max_agents": "int (lead only, subtree excl. self)", "max_sources": "int"},
 "exclude": ["str"]}
```

Output (`schemas/output.schema.json`, both agents):

```json
{"question": "str", "status": "answered|partial", "answer": "str",
 "claims": [{"claim": "str", "support": "direct|inferred",
             "sources": [{"url": "str", "title": "str", "published": "str|null", "excerpt": "str"}]}],
 "conflicts": [{"claim": "str", "source_a": "str", "source_b": "str"}],
 "confidence": "high|medium|low",
 "explored_subquestions": [{"question": "str", "status": "answered|partial", "confidence": "high|medium|low"}],
 "proposed_subquestions": ["str"], "gaps": ["str"],
 "fetch_failures": [{"url": "str", "reason": "str"}],
 "budget_used": {"agents": "int", "sources": "int"}}
```

`direct` claims require >= 1 source (schema `if/then`). No extra fields allowed.

### guard_spawn.py

- `decide(event: dict) -> dict | None`:
  - caller `researcher` -> deny any spawn;
  - caller `research-lead` -> deny unless `subagent_type` is `web-research:researcher` or `web-research:research-lead` with no `run_in_background`, `model` or `isolation`;
  - any other caller -> `None`.
- `main() -> int`: reads hook JSON from stdin; any exception exits 2 (fail closed); prints the decision JSON if any.

### Data flow

```
main agent --(research skill)--> researcher                      (lookup)
# Claude chat: subagents have no Agent tool, so only lookup and self-orchestrated patterns apply;
# a research-lead there answers alone with `partial` + `could not split`.
main agent --> researcher x N, merges itself                      (self-orchestrated)
main agent --> research-lead(d=1) --> researcher x <=4             (tree, depth 1)
main agent --> research-lead(d=2) --> research-lead(d=1) | researcher --> researcher
```

Each node reads pages via Exa search -> Exa fetch -> `agent_browser_read` -> interactive agent-browser tools (browser steps only where agent-browser exists), always with its own random `session`. Results flow up as JSON; claims and sources pass through unchanged; unparseable child output becomes a `gaps` entry.

### Enforcement

| Limit | Enforced by (Claude Code; in Claude chat, every hard row is unverified until tested there) |
|---|---|
| Leaves can't spawn | no `Agent` tool (hard) + guard (hard). Chat: no subagent gets an Agent tool |
| Depth | `remaining_depth` (prompt) + `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (hard, default 3) |
| Child type, foreground, no model/isolation override | spawn guard hook (hard) |
| Fan-out <= 4, agents per tree <= 20, sources | prompt and budget splitting (soft) |
| Lead splits questions with >= 2 sub-areas into >= 2 children (else `partial` + `could not split`) | prompt (soft) |
| `direct` claims cite only fetched/rendered pages; searches <= ~2× `max_sources` | prompt (soft) |
| Both agents keep the same Exa names, `SubagentHandback`, `no browser` reason | `tests/test_agents.py` |
| No Bash, Write or Edit | `tools` allowlist (hard) |
| Browser: http(s) pages only, no screenshot/eval/flow_*/restore, own session | prompt only (soft); agent-browser tools allowed by wildcard |
