#!/usr/bin/env python3
"""Cross-platform bidirectional Git sync helper for ~/.agents (Windows PC <-> GitHub <-> Linux VPS).

Usage:
  python ~/.agents/scripts/git_sync.py                 # pull --rebase --autostash, then commit+push if changes exist
  python ~/.agents/scripts/git_sync.py --pull-only     # pull only
  python ~/.agents/scripts/git_sync.py --message "msg" # custom commit message
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HUB_ROOT = Path.home() / ".agents"


def run_git(*args: str, check: bool = False) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(
        ["git", *args],
        cwd=str(HUB_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pull-only", action="store_true")
    ap.add_argument("--message", "-m", default="")
    args = ap.parse_args()

    if not (HUB_ROOT / ".git").exists():
        print(f"[git_sync] {HUB_ROOT} is not a Git repository yet.")
        return 1

    branch_res = run_git("rev-parse", "--abbrev-ref", "HEAD")
    branch = branch_res.stdout.strip() if branch_res.returncode == 0 and branch_res.stdout.strip() != "HEAD" else "main"

    remote_res = run_git("remote", "get-url", "origin")
    has_origin = remote_res.returncode == 0 and bool(remote_res.stdout.strip())

    if not args.pull_only:
        status = run_git("status", "--porcelain")
        if status.stdout.strip():
            run_git("add", "-A", check=True)
            # Double-check secrets are never staged
            staged = run_git("diff", "--cached", "--name-only").stdout.splitlines()
            forbidden = [f for f in staged if f.endswith("/.env") or f == ".env" or f.startswith("orca-mcp-hub/")]
            if forbidden:
                run_git("reset", "HEAD", "--", *forbidden)
                print(f"[git_sync] BLOCKED forbidden secret files from staging: {forbidden}")
                return 2
            msg = args.message.strip() or f"sync({socket.gethostname()}): update agent hub"
            c_res = run_git("commit", "-m", msg)
            if c_res.returncode == 0:
                print(f"[git_sync] Committed: {msg}")
            else:
                print(f"[git_sync] Commit skipped/failed: {c_res.stderr.strip()}")

    if not has_origin:
        print("[git_sync] No 'origin' remote configured; skipping pull/push.")
        return 0

    pull_res = run_git("pull", "--rebase", "--autostash", "origin", branch)
    if pull_res.returncode != 0:
        run_git("rebase", "--abort")
        print(f"[git_sync] Pull --rebase failed (aborted): {pull_res.stderr.strip()}")
        return 1
    print(f"[git_sync] Pulled origin/{branch}")

    if not args.pull_only:
        push_res = run_git("push", "origin", branch)
        if push_res.returncode != 0:
            print(f"[git_sync] Push failed: {push_res.stderr.strip()}")
            return 1
        print(f"[git_sync] Pushed origin/{branch}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
