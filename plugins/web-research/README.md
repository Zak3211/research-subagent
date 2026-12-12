# web-research

A `researcher` subagent for Claude Code. It answers one question at a time: it searches with Exa, reads pages (with agent-browser as a fallback for JavaScript-heavy pages), and returns a YAML result where every claim carries its sources. With `remaining_depth > 0` it can split a broad question and spawn researcher children (at most 4 per node); a hook stops it spawning any other agent type. The `research` skill tells the main agent when to do a single lookup, orchestrate lookups itself, or delegate a tree, and whether to run it in the background.

Prerequisites: the claude.ai Exa connector with a claude.ai login in Claude Code, `agent-browser` installed (`npm i -g agent-browser && agent-browser install --with-deps`), and `python3` on PATH. See the repository README.
