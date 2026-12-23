import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import os from "node:os";
import path from "node:path";

const HUB_ROOT = path.join(os.homedir(), ".agents");
const GIT_TIMEOUT_MS = 25000;

let syncQueue: Promise<void> = Promise.resolve();

function runGit(args: string[]): Promise<{ code: number; stdout: string; stderr: string }> {
  return new Promise((resolve) => {
    execFile(
      "git",
      args,
      {
        cwd: HUB_ROOT,
        timeout: GIT_TIMEOUT_MS,
        windowsHide: true,
        env: { ...process.env, GIT_TERMINAL_PROMPT: "0" },
      },
      (error, stdout, stderr) => {
        if (!error) {
          resolve({ code: 0, stdout: String(stdout).trim(), stderr: String(stderr).trim() });
          return;
        }
        const exitCode = typeof error.code === "number" ? error.code : 1;
        resolve({
          code: exitCode,
          stdout: String(stdout ?? "").trim(),
          stderr: String(stderr ?? error.message ?? "").trim(),
        });
      },
    );
  });
}

async function performMemoryGitSync(commitMessage: string): Promise<void> {
  if (!existsSync(path.join(HUB_ROOT, ".git"))) {
    return;
  }

  // Stage ONLY memory/ so unrelated local edits are never swept into auto-commits
  const addRes = await runGit(["add", "--", "memory"]);
  if (addRes.code !== 0) {
    console.error(`[paseo-mcp-hub] git-sync add failed: ${addRes.stderr}`);
    return;
  }

  // Check whether memory/ actually has staged changes
  const diffRes = await runGit(["diff", "--cached", "--quiet", "--", "memory"]);
  if (diffRes.code === 1) {
    const safeMsg = commitMessage.replace(/[\r\n]+/g, " ").slice(0, 120);
    const commitRes = await runGit(["commit", "-m", safeMsg, "--", "memory"]);
    if (commitRes.code !== 0) {
      console.error(`[paseo-mcp-hub] git-sync commit failed: ${commitRes.stderr}`);
      return;
    }
    console.log(`[paseo-mcp-hub] git-sync committed: ${safeMsg}`);
  }

  // Push only if an origin remote is configured
  const remoteRes = await runGit(["remote", "get-url", "origin"]);
  if (remoteRes.code !== 0 || !remoteRes.stdout) {
    console.log("[paseo-mcp-hub] git-sync skipped push (no 'origin' remote configured)");
    return;
  }

  const branchRes = await runGit(["rev-parse", "--abbrev-ref", "HEAD"]);
  const branch = branchRes.code === 0 && branchRes.stdout && branchRes.stdout !== "HEAD"
    ? branchRes.stdout
    : "main";

  const pullRes = await runGit(["pull", "--rebase", "--autostash", "origin", branch]);
  if (pullRes.code !== 0) {
    // Abort incomplete rebase so repo never gets stuck in detached rebase state
    await runGit(["rebase", "--abort"]);
    console.error(`[paseo-mcp-hub] git-sync pull --rebase failed (aborted): ${pullRes.stderr}`);
    return;
  }

  const pushRes = await runGit(["push", "origin", branch]);
  if (pushRes.code !== 0) {
    console.error(`[paseo-mcp-hub] git-sync push failed: ${pushRes.stderr}`);
    return;
  }

  console.log(`[paseo-mcp-hub] git-sync pushed memory/ to origin/${branch}`);
}

export function triggerMemoryGitSyncAsync(commitMessage: string): {
  scheduled: boolean;
  reason: string;
} {
  if (!existsSync(path.join(HUB_ROOT, ".git"))) {
    return {
      scheduled: false,
      reason: "Git sync skipped (~/.agents is not initialized as a Git repo yet)",
    };
  }

  syncQueue = syncQueue
    .then(() => performMemoryGitSync(commitMessage))
    .catch((err) => {
      console.error(`[paseo-mcp-hub] git-sync unexpected error: ${String(err)}`);
    });

  return {
    scheduled: true,
    reason: "Async git commit & push scheduled for ~/.agents/memory/",
  };
}
