#!/usr/bin/env bash
# One-command Linux VPS bootstrap for unified ~/.agents hub + Paseo MCP & Memory plugin.
#
# Usage on Linux VPS:
#   bash vps_bootstrap.sh git@github.com:<your-user>/<private-repo>.git
# Or if ~/.agents is already cloned:
#   bash ~/.agents/scripts/vps_bootstrap.sh

set -euo pipefail

REPO_URL="${1:-}"
HUB_DIR="${HOME}/.agents"

echo "=== 1. Syncing ~/.agents repository ==="
if [ -d "${HUB_DIR}/.git" ]; then
  git -C "${HUB_DIR}" pull --rebase --autostash
elif [ -n "${REPO_URL}" ]; then
  if [ -d "${HUB_DIR}" ]; then
    echo "ERROR: ${HUB_DIR} exists but is not a git repo. Move or back it up first." >&2
    exit 1
  fi
  git clone "${REPO_URL}" "${HUB_DIR}"
else
  echo "Usage: bash vps_bootstrap.sh <private-github-repo-url>" >&2
  exit 1
fi

echo "=== 2. Checking secrets file (~/.agents/mcp/.env) ==="
if [ ! -f "${HUB_DIR}/mcp/.env" ]; then
  cp "${HUB_DIR}/mcp/.env.example" "${HUB_DIR}/mcp/.env"
  chmod 600 "${HUB_DIR}/mcp/.env"
  echo "  [ACTION REQUIRED] Created ${HUB_DIR}/mcp/.env from template."
  echo "  Copy your real .env from PC via scp:"
  echo "    scp C:\\Users\\tianyilu\\.agents\\mcp\\.env <vps-user>@<vps-host>:~/.agents/mcp/.env"
else
  chmod 600 "${HUB_DIR}/mcp/.env"
  echo "  [OK] ${HUB_DIR}/mcp/.env exists (permissions set to 600)"
fi

echo "=== 3. Running cross-platform skill & AGENTS.md linker ==="
python3 "${HUB_DIR}/sync_hub.py"

echo "=== 4. Registering paseo-mcp-hub plugin in Paseo ==="
if command -v paseo >/dev/null 2>&1; then
  PASEO_CFG="${HOME}/.paseo/config.json"
  if [ -f "${PASEO_CFG}" ]; then
    python3 - "${PASEO_CFG}" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
cfg = json.loads(p.read_text(encoding="utf-8"))
if cfg.get("pluginsEnabled") is not True:
    cfg["pluginsEnabled"] = True
    p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("  Enabled pluginsEnabled=true in ~/.paseo/config.json")
PY
    paseo reload --json >/dev/null || true
  fi

  if paseo plugin ls 2>/dev/null | grep -q "paseo-mcp-hub"; then
    paseo plugin reload paseo-mcp-hub
  else
    paseo plugin install "${HUB_DIR}/paseo-mcp-hub"
  fi
  paseo plugin ls
else
  echo "  [WARN] 'paseo' CLI not found in PATH; install paseo-mcp-hub manually once Paseo is installed:"
  echo "         paseo plugin install ${HUB_DIR}/paseo-mcp-hub"
fi

echo ""
echo "=== Optional: Add 5-minute automatic Git sync cron on VPS ==="
echo "  (crontab -l 2>/dev/null; echo '*/5 * * * * /usr/bin/python3 ${HUB_DIR}/scripts/git_sync.py >> ${HUB_DIR}/git_sync.log 2>&1') | crontab -"
echo "Done."
