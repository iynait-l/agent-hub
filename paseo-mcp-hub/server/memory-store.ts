import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

export const MEMORY_ROOT = path.join(os.homedir(), ".agents", "memory");
export const GLOBAL_INDEX_PATH = path.join(MEMORY_ROOT, "MEMORY.md");
export const TOPICS_DIR = path.join(MEMORY_ROOT, "topics");
export const PROJECTS_DIR = path.join(MEMORY_ROOT, "projects");

const MAX_GLOBAL_INDEX_BYTES = 4500;
const MAX_PROJECT_INDEX_BYTES = 3000;
const IS_WIN = process.platform === "win32";

export interface ProjectMeta {
  slug: string;
  label?: string;
  cwd?: string;
  cwds?: string[];
  repoNames?: string[];
  updatedAt?: string;
}

export interface MatchedProject {
  slug: string;
  dir: string;
  meta: ProjectMeta;
}

function normalizePathForMatch(p: string): string {
  const cleaned = p.trim();
  if (!cleaned) return "";
  // Handle Windows-style paths cleanly even when parsed on Linux (and vice versa)
  const isWinStyle = /^[A-Za-z]:[\\/]/.test(cleaned) || cleaned.startsWith("\\\\");
  if (IS_WIN || isWinStyle) {
    const base = isWinStyle ? cleaned : path.resolve(cleaned);
    return base.replace(/\//g, "\\").replace(/\\+$/, "").toLowerCase();
  }
  return path.resolve(cleaned).replace(/\/+$/, "");
}

function isSameOrChildPath(candidate: string, root: string): boolean {
  if (!candidate || !root) return false;
  if (candidate === root) return true;
  const sep = root.includes("\\") ? "\\" : "/";
  return candidate.startsWith(root + sep);
}

function truncateUtf8OnLine(text: string, maxBytes: number): { text: string; truncated: boolean } {
  if (Buffer.byteLength(text, "utf8") <= maxBytes) {
    return { text, truncated: false };
  }
  const lines = text.split(/\r?\n/);
  const kept: string[] = [];
  let used = 0;
  for (const line of lines) {
    const lineBytes = Buffer.byteLength(line + "\n", "utf8");
    if (used + lineBytes > maxBytes) break;
    kept.push(line);
    used += lineBytes;
  }
  return {
    text: kept.join("\n") + "\n\n... (truncated at size limit; use memory_search for full details)",
    truncated: true,
  };
}

export function findProjectMemoryForCwd(cwd: string): MatchedProject | null {
  if (!cwd || !existsSync(PROJECTS_DIR)) return null;
  let normCwd: string;
  try {
    normCwd = normalizePathForMatch(cwd);
  } catch {
    return null;
  }
  if (!normCwd) return null;
  const cwdSegments = normCwd.split(/[\\/]+/).filter(Boolean).map((s) => s.toLowerCase());

  let best: MatchedProject | null = null;
  let bestScore = -1;

  for (const entry of readdirSync(PROJECTS_DIR, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const dir = path.join(PROJECTS_DIR, entry.name);
    const metaPath = path.join(dir, "meta.json");
    if (!existsSync(metaPath)) continue;
    try {
      const meta = JSON.parse(readFileSync(metaPath, "utf8")) as ProjectMeta;
      if (!meta || typeof meta !== "object") continue;

      const candidateRoots = [
        ...(typeof meta.cwd === "string" && meta.cwd.trim() ? [meta.cwd] : []),
        ...(Array.isArray(meta.cwds) ? meta.cwds.filter((x) => typeof x === "string" && x.trim()) : []),
      ];

      // 1. Exact or prefix path match (highest priority, longest prefix wins)
      for (const rawRoot of candidateRoots) {
        const normRoot = normalizePathForMatch(rawRoot);
        if (isSameOrChildPath(normCwd, normRoot)) {
          const score = 10000 + normRoot.length;
          if (score > bestScore) {
            best = { slug: entry.name, dir, meta };
            bestScore = score;
          }
        }
      }

      // 2. Cross-platform fallback: match by explicit repoNames segment (e.g., on Linux VPS)
      if (Array.isArray(meta.repoNames)) {
        for (const repoName of meta.repoNames) {
          if (typeof repoName !== "string" || !repoName.trim()) continue;
          const needle = repoName.trim().toLowerCase();
          if (cwdSegments.includes(needle)) {
            const score = 100 + needle.length;
            if (score > bestScore) {
              best = { slug: entry.name, dir, meta };
              bestScore = score;
            }
          }
        }
      }
    } catch {
      // ignore malformed project meta
    }
  }

  return best;
}

export function buildMemorySystemPrompt(cwd: string): string | null {
  const sections: string[] = [];

  if (existsSync(GLOBAL_INDEX_PATH)) {
    const rawGlobal = readFileSync(GLOBAL_INDEX_PATH, "utf8").trim();
    if (rawGlobal) {
      const { text } = truncateUtf8OnLine(rawGlobal, MAX_GLOBAL_INDEX_BYTES);
      sections.push(text);
    }
  }

  const matchedProject = findProjectMemoryForCwd(cwd);
  if (matchedProject) {
    const projMemPath = path.join(matchedProject.dir, "MEMORY.md");
    if (existsSync(projMemPath)) {
      const rawProj = readFileSync(projMemPath, "utf8").trim();
      if (rawProj) {
        const { text } = truncateUtf8OnLine(rawProj, MAX_PROJECT_INDEX_BYTES);
        const locationLabel = matchedProject.meta.cwd ?? matchedProject.meta.cwds?.[0] ?? matchedProject.slug;
        sections.push(
          `## Active Project Memory (${matchedProject.meta.label ?? matchedProject.slug} — ${locationLabel})\n\n${text}`,
        );
      }
    }
  }

  if (sections.length === 0) return null;

  const protocol = [
    "## Shared Memory Protocol",
    `- Detailed topic notes and archived Codex history are stored under \`${TOPICS_DIR}\`.`,
    "- Call `memory_search` before guessing historical decisions, file paths, or past lessons.",
    "- Call `memory_save` when the user explicitly asks to remember a preference/correction or establishes a durable project rule. Never store credentials, tokens, or transient task logs.",
  ].join("\n");

  return `<shared_agent_memory>\n${sections.join("\n\n")}\n\n${protocol}\n</shared_agent_memory>`;
}

interface SearchHit {
  file: string;
  heading: string;
  score: number;
  excerpt: string;
}

function tokenizeQuery(query: string): string[] {
  const cleaned = query.trim().toLowerCase();
  if (!cleaned) return [];
  const rawTokens = cleaned
    .split(/[\s,，。、；;：:\/\\|()（）\[\]【】"'`]+/)
    .filter((t) => t.length > 0);
  const out = new Set<string>(rawTokens);
  for (const tok of rawTokens) {
    if (/^[\u4e00-\u9fff]{4,}$/.test(tok)) {
      for (let i = 0; i < tok.length - 1; i += 2) {
        out.add(tok.slice(i, i + 2));
      }
    }
  }
  return [...out];
}

function collectMarkdownFiles(
  scope: "all" | "global" | "project" | "topics",
  cwd?: string,
): Array<{ file: string; label: string; isArchive: boolean }> {
  const files: Array<{ file: string; label: string; isArchive: boolean }> = [];

  const addFile = (file: string, label: string, isArchive = false) => {
    if (existsSync(file)) files.push({ file, label, isArchive });
  };

  if (scope === "all" || scope === "global") {
    addFile(GLOBAL_INDEX_PATH, "MEMORY.md");
  }

  if (scope === "all" || scope === "global" || scope === "topics") {
    if (existsSync(TOPICS_DIR)) {
      for (const entry of readdirSync(TOPICS_DIR, { withFileTypes: true })) {
        if (entry.isFile() && entry.name.toLowerCase().endsWith(".md")) {
          addFile(
            path.join(TOPICS_DIR, entry.name),
            `topics/${entry.name}`,
            entry.name.includes("legacy_archive"),
          );
        }
      }
    }
  }

  if (scope === "all" || scope === "project") {
    if (scope === "project" && cwd) {
      const matched = findProjectMemoryForCwd(cwd);
      if (matched) {
        for (const entry of readdirSync(matched.dir, { withFileTypes: true })) {
          if (entry.isFile() && entry.name.toLowerCase().endsWith(".md")) {
            addFile(path.join(matched.dir, entry.name), `projects/${matched.slug}/${entry.name}`);
          }
        }
      }
    } else if (existsSync(PROJECTS_DIR)) {
      for (const projEntry of readdirSync(PROJECTS_DIR, { withFileTypes: true })) {
        if (!projEntry.isDirectory()) continue;
        const pdir = path.join(PROJECTS_DIR, projEntry.name);
        for (const entry of readdirSync(pdir, { withFileTypes: true })) {
          if (entry.isFile() && entry.name.toLowerCase().endsWith(".md")) {
            addFile(path.join(pdir, entry.name), `projects/${projEntry.name}/${entry.name}`);
          }
        }
      }
    }
  }

  return files;
}

export function searchMemories(params: {
  query: string;
  scope?: "all" | "global" | "project" | "topics";
  cwd?: string;
  limit?: number;
}): { hits: SearchHit[]; totalScannedFiles: number } {
  const scope = params.scope ?? "all";
  const limit = Math.max(1, Math.min(params.limit ?? 6, 15));
  const queryLower = params.query.trim().toLowerCase();
  const tokens = tokenizeQuery(params.query);
  const files = collectMarkdownFiles(scope, params.cwd);

  if (!queryLower || tokens.length === 0) {
    return { hits: [], totalScannedFiles: files.length };
  }

  const hits: SearchHit[] = [];

  for (const item of files) {
    let raw: string;
    try {
      raw = readFileSync(item.file, "utf8");
    } catch {
      continue;
    }

    const lines = raw.split(/\r?\n/);
    let currentHeading = item.label;
    let buf: string[] = [];

    const flushChunk = () => {
      const chunkText = buf.join("\n").trim();
      buf = [];
      if (!chunkText) return;
      const hay = (currentHeading + "\n" + chunkText).toLowerCase();
      let matchedTokens = 0;
      let score = 0;
      if (hay.includes(queryLower)) {
        score += 10;
      }
      for (const tok of tokens) {
        if (hay.includes(tok)) {
          matchedTokens += 1;
          score += tok.length >= 3 ? 3 : 1.5;
        }
      }
      if (matchedTokens === 0) return;
      if (item.isArchive) score *= 0.75;

      const excerpt = chunkText.length > 650 ? chunkText.slice(0, 650) + "…" : chunkText;
      hits.push({
        file: item.label,
        heading: currentHeading,
        score: Math.round(score * 100) / 100,
        excerpt,
      });
    };

    for (const line of lines) {
      if (/^#{1,4}\s+/.test(line)) {
        flushChunk();
        currentHeading = line.replace(/^#{1,4}\s+/, "").trim();
      } else {
        buf.push(line);
        if (buf.length >= 18 && line.trim() === "") {
          flushChunk();
        }
      }
    }
    flushChunk();
  }

  hits.sort((a, b) => b.score - a.score);
  return { hits: hits.slice(0, limit), totalScannedFiles: files.length };
}

function makeSlug(raw: string, fallbackPrefix: string): string {
  const ascii = raw
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9_\u4e00-\u9fff]+/g, "-")
    .replace(/^[-_]+|[-_]+$/g, "")
    .slice(0, 64);
  if (ascii && !/^[.-]+$/.test(ascii)) {
    return ascii;
  }
  const digest = createHash("sha1").update(raw).digest("hex").slice(0, 8);
  return `${fallbackPrefix}-${digest}`;
}

function containsLikelySecret(text: string): boolean {
  return (
    /\b(?:sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|Bearer\s+[A-Za-z0-9._\-+/=]{20,})\b/i.test(
      text,
    ) ||
    /(?:api[_-]?key|token|password|secret)\s*[:=]\s*["']?[A-Za-z0-9._\-+/=]{20,}/i.test(text)
  );
}

function upsertIndexPointer(indexPath: string, heading: string, relLink: string, bulletLine: string): number {
  const content = existsSync(indexPath)
    ? readFileSync(indexPath, "utf8")
    : "# Memory Index\n";

  const lines = content.split(/\r?\n/);
  const existingIdx = lines.findIndex((l) => l.includes(`(${relLink})`) || l.includes(`\`${relLink}\``));
  if (existingIdx >= 0) {
    lines[existingIdx] = bulletLine;
  } else {
    const secIdx = lines.findIndex((l) => l.trim().toLowerCase() === heading.toLowerCase());
    if (secIdx >= 0) {
      let insertAt = secIdx + 1;
      while (insertAt < lines.length && !lines[insertAt].startsWith("## ")) {
        insertAt += 1;
      }
      while (insertAt > secIdx + 1 && lines[insertAt - 1].trim() === "") {
        insertAt -= 1;
      }
      lines.splice(insertAt, 0, bulletLine);
    } else {
      if (lines.length > 0 && lines[lines.length - 1].trim() !== "") {
        lines.push("");
      }
      lines.push(heading, bulletLine);
    }
  }

  const nextContent = lines.join("\n").replace(/\n{3,}/g, "\n\n").trimEnd() + "\n";
  writeFileSync(indexPath, nextContent, "utf8");
  return Buffer.byteLength(nextContent, "utf8");
}

export function saveMemory(params: {
  scope: "global" | "project";
  title: string;
  summary: string;
  content: string;
  filename?: string;
  category?: string;
  cwd?: string;
}): {
  ok: boolean;
  error?: string;
  notePath?: string;
  indexPath?: string;
  indexBytes?: number;
  warning?: string;
} {
  const title = params.title.trim();
  const summary = params.summary.trim().replace(/\r?\n+/g, " ");
  const body = params.content.trim();
  if (!title || !summary || !body) {
    return { ok: false, error: "title, summary, and content are all required." };
  }
  if (containsLikelySecret(body) || containsLikelySecret(summary)) {
    return {
      ok: false,
      error: "Refused to save memory: content appears to contain an API key, token, or secret.",
    };
  }

  const today = new Date().toISOString().slice(0, 10);
  const category = (params.category ?? "feedback").trim() || "feedback";
  const noteSlug = makeSlug(params.filename?.replace(/\.md$/i, "") || title, "note");
  const noteDoc = [
    "---",
    `title: ${JSON.stringify(title)}`,
    `category: ${JSON.stringify(category)}`,
    `summary: ${JSON.stringify(summary)}`,
    `updatedAt: ${today}`,
    "---",
    "",
    body,
    "",
  ].join("\n");

  if (params.scope === "global") {
    mkdirSync(TOPICS_DIR, { recursive: true });
    const noteFile = `${noteSlug}.md`;
    const notePath = path.join(TOPICS_DIR, noteFile);
    writeFileSync(notePath, noteDoc, "utf8");

    const relLink = `topics/${noteFile}`;
    const bullet = `- **${title}** (\`${relLink}\`): ${summary} (${today})`;
    const indexBytes = upsertIndexPointer(GLOBAL_INDEX_PATH, "## Key Preferences & Corrections", relLink, bullet);
    const warning =
      indexBytes > MAX_GLOBAL_INDEX_BYTES
        ? `Warning: MEMORY.md is ${indexBytes} bytes (over ${MAX_GLOBAL_INDEX_BYTES}-byte injection budget); consider pruning older entries.`
        : undefined;
    return { ok: true, notePath, indexPath: GLOBAL_INDEX_PATH, indexBytes, warning };
  }

  if (!params.cwd || !params.cwd.trim()) {
    return { ok: false, error: "Project scope requires a working directory (cwd)." };
  }
  mkdirSync(PROJECTS_DIR, { recursive: true });
  let matched = findProjectMemoryForCwd(params.cwd);
  if (!matched) {
    const resolvedCwd = path.resolve(params.cwd);
    const baseName = path.basename(resolvedCwd.replace(/[\\/]+$/, "")) || "project";
    const hash = createHash("sha1").update(normalizePathForMatch(resolvedCwd)).digest("hex").slice(0, 6);
    const projSlug = `${makeSlug(baseName, "proj")}-${hash}`;
    const projDir = path.join(PROJECTS_DIR, projSlug);
    mkdirSync(projDir, { recursive: true });
    const meta: ProjectMeta = {
      slug: projSlug,
      label: baseName,
      cwd: resolvedCwd,
      cwds: [resolvedCwd],
      repoNames: [baseName],
      updatedAt: new Date().toISOString(),
    };
    writeFileSync(path.join(projDir, "meta.json"), JSON.stringify(meta, null, 2) + "\n", "utf8");
    const initIndex = `# Project Memory — ${baseName}\n\n## Notes\n`;
    writeFileSync(path.join(projDir, "MEMORY.md"), initIndex, "utf8");
    matched = { slug: projSlug, dir: projDir, meta };
  }

  const noteFile = `${noteSlug}.md`;
  const notePath = path.join(matched.dir, noteFile);
  writeFileSync(notePath, noteDoc, "utf8");

  const indexPath = path.join(matched.dir, "MEMORY.md");
  const bullet = `- **${title}** (\`${noteFile}\`): ${summary} (${today})`;
  const indexBytes = upsertIndexPointer(indexPath, "## Notes", noteFile, bullet);
  const warning =
    indexBytes > MAX_PROJECT_INDEX_BYTES
      ? `Warning: project MEMORY.md is ${indexBytes} bytes (over ${MAX_PROJECT_INDEX_BYTES}-byte injection budget).`
      : undefined;
  return { ok: true, notePath, indexPath, indexBytes, warning };
}
