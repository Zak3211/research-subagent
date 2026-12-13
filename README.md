# research-subagent

Plugin marketplace for the web-research subagent. Runs in Claude Code and, as a packaged plugin, in Claude chat.

## Install

```
/plugin marketplace add Zak3211/research-subagent
/plugin install web-research@research-subagent
```

## web-research prerequisites (once per machine)

1. **Exa**: add the Exa connector on claude.ai and sign in to Claude Code with that claude.ai account (`/status` should show a claude.ai login; `/mcp` should list `claude.ai Exa`). No API key is stored in this plugin.
2. **agent-browser** (optional fallback; for Claude chat see below): `npm i -g agent-browser && agent-browser install --with-deps` (drop `--with-deps` on macOS/Windows). Check with `agent-browser doctor`.
3. **python3** on PATH (for the spawn-guard hook).

## Usage

The main agent loads the `research` skill and calls `web-research:researcher` (one question) or `web-research:research-lead` (broad topic) with a JSON request; both return JSON. See `plugins/web-research/skills/research/SKILL.md` and `plugins/web-research/schemas/`.

## Claude chat

Package the plugin and install the file from a chat:

```
cd plugins/web-research && zip -qr /tmp/web-research.plugin . -x "tests/*" "*__pycache__*" ".pytest_cache/*" "*.DS_Store"
```

In chat, subagents can't spawn agents, so the main conversation orchestrates `researcher` leaves itself (see the `research` skill). The chat copy doesn't update from GitHub: repackage and reinstall after changes.

### agent-browser in Claude chat

The chat sandbox can't run agent-browser (the program isn't there and its network only reaches package registries), so it runs on Zak's Windows PC instead and reaches chat through the Claude desktop app:

- Installed on Windows (not WSL): `npm i -g agent-browser` then `agent-browser install` (Chrome for Testing in `%USERPROFILE%\.agent-browser\browsers`). Check with `agent-browser doctor`.
- Registered in `%APPDATA%\Claude\claude_desktop_config.json` under `mcpServers`:
  `"agent-browser": {"command": "C:\\Users\\Admin\\AppData\\Local\\Programs\\nodejs\\agent-browser.cmd", "args": ["mcp"]}` (full path to the `.cmd` shim, so the launch doesn't depend on PATH or shell resolution). Backup of the previous config: `claude_desktop_config.json.bak-2026-12-13`.
- In chat its tools are `mcp__remote-devices__agent-browser__agent_browser_*`; both agents list that name. They exist only while the PC is on and the desktop app is open; otherwise agents record `no browser`.
- After a config change, restart the Claude desktop app. `get_device_info` (field `localMcpServers`) shows whether the server is announced, failed or not started.
