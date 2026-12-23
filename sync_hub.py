#!/usr/bin/env python3
"""Unified Agent Hub synchronization & verification script (Windows + Linux/macOS).

Manages:
  - Single source of truth for portable skills in ~/.agents/skills
  - 1-level links into Codex (~/.codex/skills), Claude (~/.claude/skills), and Antigravity/Orca (~/.gemini/config/skills)
    * Windows: NTFS Directory Junctions (mklink /J)
    * Linux/macOS: POSIX symlinks (os.symlink) + automatic skip of Windows-only local skills
  - Unified global rules ~/.agents/AGENTS.md linked into Codex / Claude / Antigravity (~/.gemini/config/GEMINI.md)
  - Removes duplicate legacy ~/.gemini/GEMINI.md if it points to the same rules file
  - Preserves external junctions (e.g. gf-ths/subskills/* pointing to D:\\citic\\...) on Windows
  - Generates Orca local MCP hub plugin (~/.agents/orca-mcp-hub/orca-plugin.json) from ~/.agents/mcp/registry.json + .env
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IS_WINDOWS = os.name == "nt"

HOME = Path.home()
HUB_ROOT = HOME / ".agents"
SKILLS_HUB = HUB_ROOT / "skills"
SKILLS_DISABLED = HUB_ROOT / "skills-disabled"
BACKUPS_ROOT = HUB_ROOT / ".backups"

CODEX_SKILLS = HOME / ".codex" / "skills"
CLAUDE_SKILLS = HOME / ".claude" / "skills"
GEMINI_SKILLS = HOME / ".gemini" / "config" / "skills"

AGENTS_MD_SRC = HUB_ROOT / "AGENTS.md"
AGENTS_MD_TARGETS: list[Path] = [
    HOME / ".codex" / "AGENTS.md",
    HOME / ".claude" / "CLAUDE.md",
    HOME / ".gemini" / "config" / "GEMINI.md",
]
LEGACY_DUPLICATE_GEMINI_MD = HOME / ".gemini" / "GEMINI.md"

MCP_DIR = HUB_ROOT / "mcp"
MCP_REGISTRY = MCP_DIR / "registry.json"
MCP_DOTENV = MCP_DIR / ".env"
ORCA_MCP_HUB = HUB_ROOT / "orca-mcp-hub"
ORCA_MCP_PLUGIN_JSON = ORCA_MCP_HUB / "orca-plugin.json"

LINKED_SKILL_TARGETS: list[tuple[Path, str]] = [
    (CODEX_SKILLS, "codex"),
    (CLAUDE_SKILLS, "claude"),
    (GEMINI_SKILLS, "antigravity"),
]

# Selected top-level skills (11 on Windows; 8 cross-platform on Linux/macOS)
SELECTED_SKILLS: list[str] = [
    # A. 投研数据与检索
    "local-document-search",
    "wind-mcp-skill",
    "wind-find-finance-skill",
    "eastmoney-mx",
    # B. 投研分析与复盘
    "market-environment-analysis",
    "post-market-debrief",
    # C. 个人定制卖方写作与周报
    "complete-sell-side-strategy-paragraphs",
    "institutional-research-docx-to-slides",
    "gf-ths",
    # D. 通用文档与代码图谱
    "officecli",
    "graphify",
]

# Skills tightly coupled to local Windows paths / binaries — automatically skipped on Linux/macOS
WINDOWS_ONLY_SKILLS: set[str] = {
    "local-document-search",  # requires local D:\citic + CiticSearch
    "gf-ths",                 # subskills junction to D:\citic\...\广发同花顺 周四收盘\skills
    "officecli",              # requires Windows officecli.EXE
}

GF_THS_SUBSKILLS: list[str] = [
    "gf-ths-report-outline",
    "gf-ths-recent-news",
    "gf-ths-market-outlook",
    "gf-ths-update-db",
]

EASTMONEY_SUBSKILLS: list[str] = [
    "mx-finance-data",
    "mx-finance-search",
    "mx-macro-data",
    "mx-stocks-screener",
    "mx-financial-assistant",
    "comparable-company-analysis",
    "stock-earnings-review",
    "industry-research-report",
    "industry-stock-tracker",
    "initiation-of-coverage-or-deep-dive",
    "topic-research-report",
    "stock-diagnosis",
    "fund-diagnosis",
    "stock-market-hotspot-discovery",
]

DISABLED_SKILLS: list[str] = [
    "ncm-cli-setup",
    "netease-music-assistant",
    "netease-music-cli",
]


def active_skills() -> list[str]:
    if IS_WINDOWS:
        return list(SELECTED_SKILLS)
    return [s for s in SELECTED_SKILLS if s not in WINDOWS_ONLY_SKILLS]


def is_link_or_junction(p: Path) -> bool:
    if p.is_symlink():
        return True
    if hasattr(os.path, "isjunction"):
        try:
            if os.path.isjunction(p):
                return True
        except OSError:
            pass
    try:
        os.readlink(p)
        return True
    except OSError:
        return False


def read_link_target(p: Path) -> Path | None:
    try:
        raw = os.readlink(p)
        if raw.startswith("\\\\?\\"):
            raw = raw[4:]
        return Path(raw)
    except OSError:
        return None


def remove_dir_link(p: Path) -> None:
    if not is_link_or_junction(p):
        raise RuntimeError(f"Refusing to remove non-link: {p}")
    if IS_WINDOWS and not p.is_symlink():
        os.rmdir(p)
    else:
        p.unlink()


def create_dir_link(link_path: Path, target_path: Path) -> None:
    link_path.parent.mkdir(parents=True, exist_ok=True)
    real_target = target_path
    while is_link_or_junction(real_target):
        nxt = read_link_target(real_target)
        if not nxt or nxt == real_target:
            break
        real_target = nxt

    if IS_WINDOWS:
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link_path), str(real_target)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            raise RuntimeError(
                f"mklink /J failed for {link_path} -> {real_target}: {res.stderr or res.stdout}"
            )
    else:
        os.symlink(real_target, link_path, target_is_directory=True)


def backup_path(src: Path, backup_dir: Path, label: str) -> None:
    dst = backup_dir / label / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, symlinks=True)
    else:
        shutil.copy2(src, dst)


def sync_agents_md(dry_run: bool = False) -> None:
    if not AGENTS_MD_SRC.exists():
        print(f"  [WARN] Missing {AGENTS_MD_SRC}; skipping AGENTS.md sync")
        return

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUPS_ROOT / f"agents_md_{ts}"
    print(f"\n=== Syncing {AGENTS_MD_SRC} across harnesses (dry_run={dry_run}) ===")

    # Remove legacy duplicate ~/.gemini/GEMINI.md if it duplicates AGENTS.md
    if LEGACY_DUPLICATE_GEMINI_MD.exists() or LEGACY_DUPLICATE_GEMINI_MD.is_symlink():
        should_remove = False
        try:
            if os.path.samefile(AGENTS_MD_SRC, LEGACY_DUPLICATE_GEMINI_MD):
                should_remove = True
            elif LEGACY_DUPLICATE_GEMINI_MD.stat().st_size == 0:
                should_remove = True
        except OSError:
            should_remove = LEGACY_DUPLICATE_GEMINI_MD.is_symlink()
        if should_remove:
            print(f"  [REMOVE DUP] {LEGACY_DUPLICATE_GEMINI_MD} (keep ~/.gemini/config/GEMINI.md only)")
            if not dry_run:
                LEGACY_DUPLICATE_GEMINI_MD.unlink()

    for tgt in AGENTS_MD_TARGETS:
        if tgt.exists() or tgt.is_symlink():
            try:
                if os.path.samefile(AGENTS_MD_SRC, tgt):
                    print(f"  [OK] {tgt}")
                    continue
            except OSError:
                pass
            print(f"  [RELINK] {tgt} -> {AGENTS_MD_SRC}")
            if not dry_run:
                if tgt.exists():
                    backup_path(tgt, backup_dir, tgt.parent.name)
                tgt.unlink()
        else:
            print(f"  [LINK] {tgt} -> {AGENTS_MD_SRC}")

        if not dry_run:
            tgt.parent.mkdir(parents=True, exist_ok=True)
            if IS_WINDOWS:
                os.link(AGENTS_MD_SRC, tgt)
            else:
                try:
                    os.link(AGENTS_MD_SRC, tgt)
                except OSError:
                    os.symlink(AGENTS_MD_SRC, tgt)


def consolidate_skills(dry_run: bool = False) -> None:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUPS_ROOT / f"skills_{ts}"
    skills_to_sync = active_skills()

    if not dry_run:
        SKILLS_HUB.mkdir(parents=True, exist_ok=True)
        if IS_WINDOWS:
            SKILLS_DISABLED.mkdir(parents=True, exist_ok=True)
        for target_root, _ in LINKED_SKILL_TARGETS:
            target_root.mkdir(parents=True, exist_ok=True)

    platform_tag = "windows" if IS_WINDOWS else sys.platform
    print(
        f"=== Consolidating {len(skills_to_sync)} active skills for {platform_tag} into {SKILLS_HUB} (dry_run={dry_run}) ==="
    )

    for name in skills_to_sync:
        hub_entry = SKILLS_HUB / name
        codex_entry = CODEX_SKILLS / name
        claude_entry = CLAUDE_SKILLS / name

        if hub_entry.exists() or is_link_or_junction(hub_entry):
            kind = f"link -> {read_link_target(hub_entry)}" if is_link_or_junction(hub_entry) else "entity"
            print(f"  [KEEP] {name} ({kind})")
        elif IS_WINDOWS and is_link_or_junction(codex_entry):
            tgt = read_link_target(codex_entry)
            print(f"  [LINK] {name}: preserve external junction -> {tgt}")
            if not dry_run and tgt is not None:
                create_dir_link(hub_entry, tgt)
        elif codex_entry.exists() and not is_link_or_junction(codex_entry):
            print(f"  [MOVE] {name}: ~/.codex/skills -> ~/.agents/skills")
            if not dry_run:
                backup_path(codex_entry, backup_dir, "codex_moved")
                shutil.move(str(codex_entry), str(hub_entry))
        elif claude_entry.exists() and not is_link_or_junction(claude_entry):
            print(f"  [MOVE] {name}: ~/.claude/skills -> ~/.agents/skills")
            if not dry_run:
                backup_path(claude_entry, backup_dir, "claude_moved")
                shutil.move(str(claude_entry), str(hub_entry))
        else:
            raise FileNotFoundError(f"Selected skill '{name}' not found in hub, codex, or claude!")

    # Remove links for Windows-only skills if running on Linux/macOS
    if not IS_WINDOWS:
        for win_only in WINDOWS_ONLY_SKILLS:
            for target_root, label in LINKED_SKILL_TARGETS:
                link = target_root / win_only
                if is_link_or_junction(link):
                    print(f"  [SKIP WIN-ONLY] unlink {label}/{win_only}")
                    if not dry_run:
                        remove_dir_link(link)

    # Archive unselected skills on Windows
    if IS_WINDOWS:
        for name in DISABLED_SKILLS:
            hub_entry = SKILLS_HUB / name
            if hub_entry.exists() and not is_link_or_junction(hub_entry):
                dst = SKILLS_DISABLED / name
                print(f"  [DISABLE] {name}: ~/.agents/skills -> ~/.agents/skills-disabled")
                if not dry_run:
                    if dst.exists():
                        backup_path(dst, backup_dir, "prev_disabled")
                        shutil.rmtree(dst)
                    shutil.move(str(hub_entry), str(dst))
            for target_root, _ in LINKED_SKILL_TARGETS:
                link = target_root / name
                if is_link_or_junction(link):
                    print(f"  [UNLINK] {link}")
                    if not dry_run:
                        remove_dir_link(link)

    # Remove legacy ~/.codex/skills/xdt-agents directory junction
    xdt_agents = CODEX_SKILLS / "xdt-agents"
    if is_link_or_junction(xdt_agents):
        print(f"  [UNLINK] legacy nested link {xdt_agents}")
        if not dry_run:
            remove_dir_link(xdt_agents)

    # Create 1-level direct links in Codex, Claude, and Antigravity
    for target_root, label in LINKED_SKILL_TARGETS:
        print(f"\n=== Linking {len(skills_to_sync)} skills into {target_root} ===")
        for name in skills_to_sync:
            hub_entry = SKILLS_HUB / name
            real_target = read_link_target(hub_entry) if is_link_or_junction(hub_entry) else hub_entry
            assert real_target is not None
            dst = target_root / name

            if is_link_or_junction(dst):
                cur_tgt = read_link_target(dst)
                if cur_tgt and os.path.normcase(str(cur_tgt)) == os.path.normcase(str(real_target)):
                    continue
                print(f"  [RELINK] {label}/{name} -> {real_target}")
                if not dry_run:
                    remove_dir_link(dst)
                    create_dir_link(dst, real_target)
            elif dst.exists():
                print(f"  [REPLACE DUP] {label}/{name} (backup + link -> {real_target})")
                if not dry_run:
                    backup_path(dst, backup_dir, f"{label}_replaced")
                    shutil.rmtree(dst)
                    create_dir_link(dst, real_target)
            else:
                print(f"  [LINK] {label}/{name} -> {real_target}")
                if not dry_run:
                    create_dir_link(dst, real_target)

    manifest = {
        "hub": str(SKILLS_HUB),
        "platform": platform_tag,
        "selectedCount": len(skills_to_sync),
        "skills": skills_to_sync,
        "skippedWindowsOnly": sorted(WINDOWS_ONLY_SKILLS) if not IS_WINDOWS else [],
        "disabledSkills": DISABLED_SKILLS,
        "linkedHarnesses": [str(root) for root, _ in LINKED_SKILL_TARGETS],
        "updatedAt": datetime.datetime.now().isoformat(),
    }
    if not dry_run:
        (HUB_ROOT / "skills-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def parse_dotenv(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    result: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        if key:
            result[key] = val
    return result


def interpolate_env(value: str, env_map: dict[str, str]) -> tuple[str, list[str]]:
    missing: list[str] = []

    def _repl(match: re.Match[str]) -> str:
        var_name = match.group(1)
        resolved = env_map.get(var_name) or os.environ.get(var_name)
        if not resolved:
            missing.append(var_name)
            return ""
        return resolved

    replaced = re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", _repl, value)
    return replaced, missing


def build_orca_mcp_servers() -> tuple[list[dict[str, object]], list[str]]:
    if not MCP_REGISTRY.exists():
        return [], [f"Missing MCP registry: {MCP_REGISTRY}"]
    doc = json.loads(MCP_REGISTRY.read_text(encoding="utf-8"))
    servers = doc.get("servers") or {}
    env_map = parse_dotenv(MCP_DOTENV)
    orca_servers: list[dict[str, object]] = []
    warnings: list[str] = []

    for name, entry in servers.items():
        if not isinstance(entry, dict) or entry.get("enabled") is False:
            continue
        srv_type = entry.get("type")
        if srv_type == "http":
            raw_url = entry.get("url")
            if not raw_url:
                warnings.append(f"Skipping '{name}': missing url")
                continue
            url, missing = interpolate_env(str(raw_url), env_map)
            headers_out: dict[str, str] = {}
            for hk, hv in (entry.get("headers") or {}).items():
                resolved_hv, h_missing = interpolate_env(str(hv), env_map)
                missing.extend(h_missing)
                headers_out[str(hk)] = resolved_hv
            if missing:
                warnings.append(f"Skipping '{name}': missing env var(s) {', '.join(sorted(set(missing)))}")
                continue
            item: dict[str, object] = {"name": name, "type": "http", "url": url}
            if headers_out:
                item["headers"] = headers_out
            orca_servers.append(item)
        elif srv_type == "stdio":
            raw_cmd = entry.get("command")
            if not raw_cmd:
                warnings.append(f"Skipping '{name}': missing command")
                continue
            cmd, missing = interpolate_env(str(raw_cmd), env_map)
            args_out: list[str] = []
            for a in entry.get("args") or []:
                ra, am = interpolate_env(str(a), env_map)
                missing.extend(am)
                args_out.append(ra)
            env_out: dict[str, str] = {}
            for ek, ev in (entry.get("env") or {}).items():
                rev, em = interpolate_env(str(ev), env_map)
                missing.extend(em)
                env_out[str(ek)] = rev
            if missing:
                warnings.append(f"Skipping '{name}': missing env var(s) {', '.join(sorted(set(missing)))}")
                continue
            item = {"name": name, "type": "stdio", "command": cmd}
            if args_out:
                item["args"] = args_out
            if env_out:
                item["env"] = env_out
            orca_servers.append(item)
        else:
            warnings.append(f"Skipping '{name}': unsupported Orca MCP transport '{srv_type}'")

    return orca_servers, warnings


def sync_orca_mcp_hub(dry_run: bool = False) -> None:
    if not IS_WINDOWS and not ORCA_MCP_HUB.exists():
        return
    print(f"\n=== Syncing Orca MCP hub plugin ({ORCA_MCP_HUB}, dry_run={dry_run}) ===")
    servers, warnings = build_orca_mcp_servers()
    for w in warnings:
        print(f"  [WARN] {w}")
    plugin_manifest = {
        "name": "orca-mcp-hub",
        "version": "1.0.0",
        "description": "Local MCP hub synced from ~/.agents/mcp/registry.json",
        "contributes": {
            "mcpServers": servers,
        },
    }
    for s in servers:
        print(f"  [MCP] {s['name']} ({s['type']})")
    if not dry_run:
        ORCA_MCP_HUB.mkdir(parents=True, exist_ok=True)
        ORCA_MCP_PLUGIN_JSON.write_text(
            json.dumps(plugin_manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def verify_all() -> int:
    print("\n=== VERIFYING UNIFIED AGENT HUB ===")
    errors = 0
    skills_to_check = active_skills()

    for name in skills_to_check:
        hub_p = SKILLS_HUB / name
        if not (hub_p / "SKILL.md").exists():
            print(f"  [FAIL] Missing SKILL.md in hub: {hub_p}")
            errors += 1
        for root, label in LINKED_SKILL_TARGETS:
            lp = root / name
            if not is_link_or_junction(lp):
                print(f"  [FAIL] Not a link/junction in {label}: {lp}")
                errors += 1
            elif not (lp / "SKILL.md").exists():
                print(f"  [FAIL] Broken link in {label}: {lp} -> {read_link_target(lp)}")
                errors += 1

    if IS_WINDOWS:
        for name in DISABLED_SKILLS:
            if (SKILLS_HUB / name).exists():
                print(f"  [FAIL] Disabled skill still in active hub: {name}")
                errors += 1

    if is_link_or_junction(CODEX_SKILLS / "xdt-agents"):
        print("  [FAIL] Legacy xdt-agents link still present in ~/.codex/skills")
        errors += 1

    em_sub_root = SKILLS_HUB / "eastmoney-mx" / "subskills"
    for sub in EASTMONEY_SUBSKILLS:
        if not (em_sub_root / sub / "SKILL.md").exists():
            print(f"  [FAIL] Missing Eastmoney subskill: {em_sub_root / sub}")
            errors += 1
        for root, label in [(SKILLS_HUB, "hub"), *LINKED_SKILL_TARGETS]:
            if (root / sub).exists() or is_link_or_junction(root / sub):
                print(f"  [FAIL] Stale top-level Eastmoney entry still present in {label}: {sub}")
                errors += 1

    if IS_WINDOWS:
        gf_sub_root = SKILLS_HUB / "gf-ths" / "subskills"
        for sub in GF_THS_SUBSKILLS:
            if not (gf_sub_root / sub / "SKILL.md").exists():
                print(f"  [FAIL] Missing gf-ths subskill: {gf_sub_root / sub}")
                errors += 1
            for root, label in [(SKILLS_HUB, "hub"), *LINKED_SKILL_TARGETS]:
                if (root / sub).exists() or is_link_or_junction(root / sub):
                    print(f"  [FAIL] Stale top-level gf-ths entry still present in {label}: {sub}")
                    errors += 1

        expected_mcps, _ = build_orca_mcp_servers()
        expected_names = [str(s["name"]) for s in expected_mcps]
        if not ORCA_MCP_PLUGIN_JSON.exists():
            print(f"  [FAIL] Missing Orca MCP plugin manifest: {ORCA_MCP_PLUGIN_JSON}")
            errors += 1
        else:
            try:
                plugin_doc = json.loads(ORCA_MCP_PLUGIN_JSON.read_text(encoding="utf-8"))
                actual_names = [
                    str(s.get("name"))
                    for s in (plugin_doc.get("contributes") or {}).get("mcpServers") or []
                    if isinstance(s, dict)
                ]
                for ename in expected_names:
                    if ename not in actual_names:
                        print(f"  [FAIL] Missing MCP server in Orca plugin manifest: {ename}")
                        errors += 1
            except Exception as exc:
                print(f"  [FAIL] Invalid JSON in {ORCA_MCP_PLUGIN_JSON}: {exc}")
                errors += 1
    else:
        expected_names = []

    # Verify AGENTS.md links & zero duplicate ~/.gemini/GEMINI.md
    if not AGENTS_MD_SRC.exists():
        print(f"  [FAIL] Missing unified AGENTS.md: {AGENTS_MD_SRC}")
        errors += 1
    else:
        for tgt in AGENTS_MD_TARGETS:
            try:
                same = tgt.exists() and os.path.samefile(AGENTS_MD_SRC, tgt)
            except OSError:
                same = False
            if not same:
                print(f"  [FAIL] AGENTS.md link broken or diverged: {tgt}")
                errors += 1
        if LEGACY_DUPLICATE_GEMINI_MD.exists() or LEGACY_DUPLICATE_GEMINI_MD.is_symlink():
            print(f"  [FAIL] Legacy duplicate still present: {LEGACY_DUPLICATE_GEMINI_MD}")
            errors += 1

    if not (HUB_ROOT / "memory" / "MEMORY.md").exists():
        print("  [FAIL] Missing ~/.agents/memory/MEMORY.md")
        errors += 1

    print(
        f"Verification complete ({'windows' if IS_WINDOWS else sys.platform}): "
        f"{len(skills_to_check)} top-level skills + {len(EASTMONEY_SUBSKILLS)} eastmoney-mx subskills"
        + (f" + {len(GF_THS_SUBSKILLS)} gf-ths subskills + {len(expected_names)} Orca MCPs" if IS_WINDOWS else "")
        + f" + AGENTS.md + memory hub checked, {errors} errors."
    )
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verify-only", action="store_true")
    args = ap.parse_args()
    if not args.verify_only:
        consolidate_skills(dry_run=args.dry_run)
        sync_agents_md(dry_run=args.dry_run)
        sync_orca_mcp_hub(dry_run=args.dry_run)
    if not args.dry_run:
        return 1 if verify_all() > 0 else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
