# Agent MCP & Memory Hub

Unifies portable MCP servers and layered cross-harness memory for all Paseo agents via the `agent.open.before` lifecycle hook.

## What it does

1. **MCP Injection**: Reads `~/.agents/mcp/registry.json` and `~/.agents/mcp/.env`, filters by provider/workspace rules, and attaches matching MCP servers.
2. **Layered Memory Injection**: Appends `~/.agents/memory/MEMORY.md` (capped at ~4.5 KB) plus any cwd-matched project memory from `~/.agents/memory/projects/<slug>/MEMORY.md` via `appendSystemPrompt`.
3. **Memory Tools**: Registers `memory_search` and `memory_save` on every agent whose provider supports plugin tools, enabling safe cross-harness memory lookup and persistence without bloating `MEMORY.md`.
