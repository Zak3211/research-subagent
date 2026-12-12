# research-subagent

Claude Code plugin marketplace for the web-research subagent.

## Install

```
/plugin marketplace add Zak3211/research-subagent
/plugin install web-research@research-subagent
```

## web-research prerequisites (once per machine)

1. **Exa**: add the Exa connector on claude.ai and sign in to Claude Code with that claude.ai account (`/status` should show a claude.ai login; `/mcp` should list `claude.ai Exa`). No API key is stored in this plugin.
2. **agent-browser**: `npm i -g agent-browser && agent-browser install --with-deps` (drop `--with-deps` on macOS/Windows). Check with `agent-browser doctor`.
3. **python3** on PATH (for the spawn-guard hook).

## Usage

The main agent loads the `research` skill and calls `web-research:researcher` (one question) or `web-research:research-lead` (broad topic) with a JSON request; both return JSON. See `plugins/web-research/skills/research/SKILL.md` and `plugins/web-research/schemas/`.
