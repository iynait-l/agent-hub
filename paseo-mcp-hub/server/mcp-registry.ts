import { existsSync, readFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

export type HttpMcpConfig = {
  type: "http";
  url: string;
  headers?: Record<string, string>;
};

export type SseMcpConfig = {
  type: "sse";
  url: string;
  headers?: Record<string, string>;
};

export type StdioMcpConfig = {
  type: "stdio";
  command: string;
  args?: string[];
  env?: Record<string, string>;
};

export type PaseoMcpServerConfig = HttpMcpConfig | SseMcpConfig | StdioMcpConfig;

interface RegistryEntry {
  enabled?: boolean;
  type: "http" | "sse" | "stdio";
  url?: string;
  headers?: Record<string, string>;
  command?: string;
  args?: string[];
  env?: Record<string, string>;
  providers?: string[];
  excludeProviders?: string[];
  cwdIncludes?: string[];
  notes?: string;
}

interface RegistryDocument {
  version?: number;
  servers?: Record<string, RegistryEntry>;
}

const HUB_MCP_DIR = path.join(os.homedir(), ".agents", "mcp");
const REGISTRY_PATH = path.join(HUB_MCP_DIR, "registry.json");
const DOTENV_PATH = path.join(HUB_MCP_DIR, ".env");

// Env keys from ~/.agents/mcp/.env that should also be forwarded into agent subprocesses
const SHARED_AGENT_ENV_KEYS = ["EM_API_KEY"];

function parseDotenv(filePath: string): Record<string, string> {
  if (!existsSync(filePath)) return {};
  const result: Record<string, string> = {};
  const content = readFileSync(filePath, "utf8");
  for (const rawLine of content.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    const eq = line.indexOf("=");
    if (eq <= 0) continue;
    const key = line.slice(0, eq).trim();
    let val = line.slice(eq + 1).trim();
    if (
      (val.startsWith('"') && val.endsWith('"')) ||
      (val.startsWith("'") && val.endsWith("'"))
    ) {
      val = val.slice(1, -1);
    }
    if (key) {
      result[key] = val;
    }
  }
  return result;
}

function interpolate(value: string, envMap: Record<string, string>): { value: string; missing: string[] } {
  const missing: string[] = [];
  const replaced = value.replace(/\$\{([A-Za-z_][A-Za-z0-9_]*)\}/g, (_match, name: string) => {
    const resolved = envMap[name] ?? process.env[name];
    if (resolved === undefined || resolved === "") {
      missing.push(name);
      return "";
    }
    return resolved;
  });
  return { value: replaced, missing };
}

function interpolateRecord(
  record: Record<string, string> | undefined,
  envMap: Record<string, string>,
): { value: Record<string, string> | undefined; missing: string[] } {
  if (!record) return { value: undefined, missing: [] };
  const out: Record<string, string> = {};
  const missing: string[] = [];
  for (const [k, v] of Object.entries(record)) {
    const res = interpolate(v, envMap);
    missing.push(...res.missing);
    out[k] = res.value;
  }
  return { value: out, missing };
}

function matchesRules(entry: RegistryEntry, provider: string, cwd: string): boolean {
  if (entry.enabled === false) return false;

  const normalizedProvider = provider.trim().toLowerCase();
  const excluded = (entry.excludeProviders ?? []).map((p) => p.trim().toLowerCase());
  if (excluded.includes(normalizedProvider)) return false;

  const allowed = (entry.providers ?? ["*"]).map((p) => p.trim().toLowerCase());
  if (!allowed.includes("*") && !allowed.includes(normalizedProvider)) return false;

  const cwdFilters = (entry.cwdIncludes ?? []).filter((s) => s.trim().length > 0);
  if (cwdFilters.length > 0) {
    const normalizedCwd = cwd.replace(/\\/g, "/").toLowerCase();
    const matched = cwdFilters.some((pattern) =>
      normalizedCwd.includes(pattern.replace(/\\/g, "/").toLowerCase()),
    );
    if (!matched) return false;
  }

  return true;
}

export function loadSharedAgentEnv(existingEnv: Record<string, string> = {}): Record<string, string> {
  const envMap = parseDotenv(DOTENV_PATH);
  const patch: Record<string, string> = {};
  for (const key of SHARED_AGENT_ENV_KEYS) {
    if (existingEnv[key]) continue;
    const val = envMap[key] ?? process.env[key];
    if (val) patch[key] = val;
  }
  return patch;
}

export function loadMcpServersForAgent(params: {
  provider: string;
  cwd: string;
  existingNames: Iterable<string>;
}): Record<string, PaseoMcpServerConfig> {
  if (!existsSync(REGISTRY_PATH)) {
    return {};
  }

  let doc: RegistryDocument;
  try {
    doc = JSON.parse(readFileSync(REGISTRY_PATH, "utf8")) as RegistryDocument;
  } catch (error) {
    console.error(`[paseo-mcp-hub] Failed to parse ${REGISTRY_PATH}:`, String(error));
    return {};
  }

  const servers = doc.servers;
  if (!servers || typeof servers !== "object") {
    return {};
  }

  const envMap = parseDotenv(DOTENV_PATH);
  const existing = new Set(params.existingNames);
  const resolved: Record<string, PaseoMcpServerConfig> = {};

  for (const [name, entry] of Object.entries(servers)) {
    if (!name || name === "paseo" || existing.has(name)) continue;
    if (!entry || typeof entry !== "object") continue;
    if (!matchesRules(entry, params.provider, params.cwd)) continue;

    if (entry.type === "http" || entry.type === "sse") {
      if (!entry.url) {
        console.error(`[paseo-mcp-hub] Skipping '${name}': missing url`);
        continue;
      }
      const urlRes = interpolate(entry.url, envMap);
      const headersRes = interpolateRecord(entry.headers, envMap);
      const missing = [...urlRes.missing, ...headersRes.missing];
      if (missing.length > 0) {
        console.error(
          `[paseo-mcp-hub] Skipping '${name}': missing env var(s) ${[...new Set(missing)].join(", ")}`,
        );
        continue;
      }
      resolved[name] = {
        type: entry.type,
        url: urlRes.value,
        ...(headersRes.value && Object.keys(headersRes.value).length > 0
          ? { headers: headersRes.value }
          : {}),
      };
    } else if (entry.type === "stdio") {
      if (!entry.command) {
        console.error(`[paseo-mcp-hub] Skipping '${name}': missing command`);
        continue;
      }
      const cmdRes = interpolate(entry.command, envMap);
      const missing = [...cmdRes.missing];
      const args: string[] = [];
      for (const arg of entry.args ?? []) {
        const argRes = interpolate(arg, envMap);
        missing.push(...argRes.missing);
        args.push(argRes.value);
      }
      const envRes = interpolateRecord(entry.env, envMap);
      missing.push(...envRes.missing);
      if (missing.length > 0) {
        console.error(
          `[paseo-mcp-hub] Skipping '${name}': missing env var(s) ${[...new Set(missing)].join(", ")}`,
        );
        continue;
      }
      resolved[name] = {
        type: "stdio",
        command: cmdRes.value,
        ...(args.length > 0 ? { args } : {}),
        ...(envRes.value && Object.keys(envRes.value).length > 0 ? { env: envRes.value } : {}),
      };
    }
  }

  return resolved;
}
