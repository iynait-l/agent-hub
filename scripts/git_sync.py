#!/usr/bin/env python3
"""Cross-platform bidirectional Git sync helper for ~/.agents (Windows PC <-> GitHub <-> Linux VPS).

Usage:
  python ~/.agents/scripts/git_sync.py                 # pull --rebase --autostash, commit+push if needed
  python ~/.agents/scripts/git_sync.py --log           # append timestamped log to ~/.agents/git_sync.log
  python ~/.agents/scripts/git_sync.py --pull-only     # pull only
  python ~/.agents/scripts/git_sync.py --message "msg" # custom commit message
"""

from __future__ import annotations

import argparse
import datetime
import os
import socket
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure") and sys.stdout is not None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HUB_ROOT = Path.home() / ".agents"
LOG_FILE = HUB_ROOT / "git_sync.log"
MAX_LOG_BYTES = 256 * 1024
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def make_logger(use_log_file: bool):
    def log(msg: str) -> None:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{ts}] {msg}"
        if not use_log_file:
            if sys.stdout is not None:
                print(line)
            return
        try:
            if LOG_FILE.exists() and LOG_FILE.stat().st_size > MAX_LOG_BYTES:
                tail = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()[-200:]
                LOG_FILE.write_text("\n".join(tail) + "\n", encoding="utf-8")
            with LOG_FILE.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass

    return log


def run_cmd(cmd: list[str], check: bool = False) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    kwargs: dict[str, object] = {
        "cwd": str(HUB_ROOT),
        "env": env,
        "capture_output": True,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "timeout": 60,
        "check": check,
    }
    if os.name == "nt" and CREATE_NO_WINDOW:
        kwargs["creationflags"] = CREATE_NO_WINDOW
    return subprocess.run(cmd, **kwargs)  # type: ignore[arg-type]


def run_git(*args: str, check: bool = False) -> subprocess.CompletedProcess[str]:
    return run_cmd(["git", *args], check=check)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pull-only", action="store_true")
    ap.add_argument("--log", action="store_true", help="Write timestamped logs to ~/.agents/git_sync.log")
    ap.add_argument("--message", "-m", default="")
    args = ap.parse_args()
    log = make_logger(args.log)

    if not (HUB_ROOT / ".git").exists():
        log(f"[git_sync] {HUB_ROOT} is not a Git repository yet.")
        return 1

    branch_res = run_git("rev-parse", "--abbrev-ref", "HEAD")
    branch = branch_res.stdout.strip() if branch_res.returncode == 0 and branch_res.stdout.strip() != "HEAD" else "main"

    remote_res = run_git("remote", "get-url", "origin")
    has_origin = remote_res.returncode == 0 and bool(remote_res.stdout.strip())

    committed = False
    if not args.pull_only:
        status = run_git("status", "--porcelain")
        if status.stdout.strip():
            run_git("add", "-A", check=True)
            staged = run_git("diff", "--cached", "--name-only").stdout.splitlines()
            forbidden = [f for f in staged if f.endswith("/.env") or f == ".env" or f.startswith("orca-mcp-hub/")]
            if forbidden:
                run_git("reset", "HEAD", "--", *forbidden)
                log(f"[git_sync] BLOCKED forbidden secret files from staging: {forbidden}")
                return 2
            if staged:
                msg = args.message.strip() or f"sync({socket.gethostname()}): update agent hub"
                c_res = run_git("commit", "-m", msg)
                if c_res.returncode == 0:
                    committed = True
                    log(f"[git_sync] Committed ({len(staged)} files): {msg}")
                else:
                    log(f"[git_sync] Commit failed: {c_res.stderr.strip()}")
                    return 1

    if not has_origin:
        log("[git_sync] No 'origin' remote configured; skipping pull/push.")
        return 0

    before_head = run_git("rev-parse", "HEAD").stdout.strip()

    pull_res = run_git("pull", "--rebase", "--autostash", "origin", branch)
    if pull_res.returncode != 0:
        run_git("rebase", "--abort")
        log(f"[git_sync] Pull --rebase failed (aborted): {pull_res.stderr.strip()}")
        return 1

    after_head = run_git("rev-parse", "HEAD").stdout.strip()
    remote_head = run_git("rev-parse", f"origin/{branch}").stdout.strip()

    pulled_new = (before_head != after_head) and not committed
    if pulled_new:
        log(f"[git_sync] Pulled new commits from origin/{branch} ({before_head[:7]} -> {after_head[:7]})")
        sync_script = HUB_ROOT / "sync_hub.py"
        if sync_script.exists():
            s_res = run_cmd([sys.executable, str(sync_script)])
            if s_res.returncode == 0:
                log("[git_sync] Ran sync_hub.py after pull (OK)")
            else:
                log(f"[git_sync] sync_hub.py returned {s_res.returncode}: {s_res.stderr.strip()}")

    if not args.pull_only and after_head != remote_head:
        push_res = run_git("push", "origin", branch)
        if push_res.returncode != 0:
            log(f"[git_sync] Push failed: {push_res.stderr.strip()}")
            return 1
        log(f"[git_sync] Pushed origin/{branch} ({after_head[:7]})")
    elif not committed and not pulled_new:
        log(f"[git_sync] Up to date ({after_head[:7]})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
