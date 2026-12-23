import { defineAgentTool, type PluginServerContext } from "@getpaseo/plugin/server";
import { z } from "zod";
import { triggerMemoryGitSyncAsync } from "./server/git-sync";
import { loadMcpServersForAgent, loadSharedAgentEnv } from "./server/mcp-registry";
import { buildMemorySystemPrompt, saveMemory, searchMemories } from "./server/memory-store";

const memorySearchTool = defineAgentTool({
  name: "memory_search",
  title: "Search Shared Agent Memory",
  description:
    "Search durable cross-harness user preferences, project memories, topic notes, and archived Codex history under ~/.agents/memory/. Use before guessing historical paths, preferences, or prior decisions.",
  input: z.object({
    query: z.string().min(1).describe("Keywords or Chinese/English phrase to search for"),
    scope: z
      .enum(["all", "global", "project", "topics"])
      .optional()
      .describe("Search scope: all (default), global, project (current workspace), or topics"),
    limit: z.number().int().min(1).max(15).optional().describe("Max snippets to return (default 6)"),
  }),
  async execute(input, { agent }) {
    const res = searchMemories({
      query: input.query,
      scope: input.scope ?? "all",
      cwd: agent.cwd,
      limit: input.limit ?? 6,
    });
    if (res.hits.length === 0) {
      return {
        text: `No memory matches found for "${input.query}" (scanned ${res.totalScannedFiles} markdown files).`,
      };
    }
    const formatted = res.hits
      .map(
        (hit, i) =>
          `[${i + 1}] ${hit.file} — ${hit.heading} (score=${hit.score})\n${hit.excerpt}`,
      )
      .join("\n\n---\n\n");
    return {
      text: `Found ${res.hits.length} match(es) across ${res.totalScannedFiles} memory files:\n\n${formatted}`,
    };
  },
});

const memorySaveTool = defineAgentTool({
  name: "memory_save",
  title: "Save Shared Agent Memory",
  description:
    "Persist a durable user preference, correction, or project convention into ~/.agents/memory/ (shared across all Paseo harnesses). Writes a detailed note file, updates the concise MEMORY.md index, and triggers async git sync if ~/.agents is a Git repository. Never store secrets, tokens, or transient task logs.",
  input: z.object({
    scope: z
      .enum(["global", "project"])
      .describe("'global' for cross-project user preferences/rules, or 'project' for the current workspace"),
    title: z.string().min(1).describe("Short descriptive title for the memory"),
    summary: z.string().min(1).describe("Concise one-line summary for MEMORY.md index"),
    content: z.string().min(1).describe("Detailed Markdown body explaining why and how to apply"),
    category: z
      .enum(["feedback", "preference", "project", "reference"])
      .optional()
      .describe("Category tag (default: feedback)"),
    filename: z
      .string()
      .optional()
      .describe("Optional stable slug/filename (without .md) to update an existing memory note cleanly"),
  }),
  async execute(input, { agent }) {
    const res = saveMemory({
      scope: input.scope,
      title: input.title,
      summary: input.summary,
      content: input.content,
      category: input.category,
      filename: input.filename,
      cwd: agent.cwd,
    });
    if (!res.ok) {
      return { isError: true, text: res.error ?? "Failed to save memory." };
    }
    const gitSync = triggerMemoryGitSyncAsync(`memory(${input.scope}): ${input.title}`);
    const lines = [
      `Saved ${input.scope} memory "${input.title}".`,
      `- Note: ${res.notePath}`,
      `- Index: ${res.indexPath} (${res.indexBytes} bytes)`,
      `- Sync: ${gitSync.reason}`,
    ];
    if (res.warning) lines.push(`- ${res.warning}`);
    return { text: lines.join("\n") };
  },
});

export default function contribute(server: PluginServerContext) {
  console.log("[paseo-mcp-hub] Registered agent.open.before MCP + Memory hub (cross-platform)");

  const removeHook = server.addHook("agent.open.before", async ({ request }) => {
    if (request.background) return;
    if (request.purpose === "history") return;

    let changed = false;
    const patch: {
      mcpServers?: typeof request.mcpServers;
      appendSystemPrompt?: string[];
      tools?: typeof request.tools;
      env?: Record<string, string>;
    } = {};

    // 1. Dynamic MCP server injection
    if (request.capabilities?.mcpServers) {
      const existingNames = Object.keys(request.mcpServers ?? {});
      const injectedMcp = loadMcpServersForAgent({
        provider: request.provider,
        cwd: request.cwd,
        existingNames,
      });
      const injectedMcpNames = Object.keys(injectedMcp);
      if (injectedMcpNames.length > 0) {
        patch.mcpServers = {
          ...request.mcpServers,
          ...injectedMcp,
        };
        changed = true;
        console.log(
          `[paseo-mcp-hub] Injecting MCP [${injectedMcpNames.join(", ")}] into ${request.provider} agent ${request.agentId}`,
        );
      }
    }

    // 2. Shared non-MCP env vars (e.g., EM_API_KEY)
    const envPatch = loadSharedAgentEnv(request.env ?? {});
    if (Object.keys(envPatch).length > 0) {
      patch.env = {
        ...(request.env ?? {}),
        ...envPatch,
      };
      changed = true;
    }

    // 3. Layered shared memory injection (global MEMORY.md + cwd-matched project MEMORY.md)
    if (request.capabilities?.appendSystemPrompt) {
      const memoryBlock = buildMemorySystemPrompt(request.cwd);
      if (memoryBlock) {
        patch.appendSystemPrompt = [...(request.appendSystemPrompt ?? []), memoryBlock];
        changed = true;
      }
    }

    // 4. Shared memory_search / memory_save agent tools
    if (request.capabilities?.tools) {
      const disabled = new Set(request.capabilities.disabledTools ?? []);
      const existingToolNames = new Set((request.tools ?? []).map((t) => t.name));
      const candidateTools = [memorySearchTool, memorySaveTool].filter(
        (t) => !disabled.has(t.name) && !existingToolNames.has(t.name),
      );
      if (candidateTools.length > 0) {
        patch.tools = [...(request.tools ?? []), ...candidateTools];
        changed = true;
      }
    }

    if (!changed) return;

    return {
      ...request,
      ...patch,
    };
  });

  return () => {
    removeHook();
  };
}
