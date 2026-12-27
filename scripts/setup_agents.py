#!/usr/bin/env python3
"""
Cross-platform skill installer for Asian Mystery Video Studio.

Installs or mirrors the repository's 13 open-standard SKILL.md skills into target agent directories
(Claude Code, Antigravity, Codex, Cursor, Windsurf, GitHub Copilot).

Usage:
  python3 scripts/setup_agents.py --list
  python3 scripts/setup_agents.py --agent claude,antigravity,codex
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_SRC = REPO_ROOT / "skills"

AGENT_TARGETS = {
    "claude": REPO_ROOT / ".claude" / "skills",
    "antigravity": REPO_ROOT / ".agents" / "skills",
    "codex": REPO_ROOT / ".codex" / "skills",
    "cursor": REPO_ROOT / ".cursor" / "skills",
    "copilot": REPO_ROOT / ".github" / "skills",
}


def list_skills() -> None:
    print("Available Studio Skills:")
    for skill_dir in sorted(p for p in SKILLS_SRC.iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        desc = ""
        if skill_md.exists():
            for line in skill_md.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("description:"):
                    desc = line.split(":", 1)[1].strip()[:95]
                    break
        print(f"  - {skill_dir.name:<28} {desc}")


def install_for_agent(agent: str, copy_mode: bool = False) -> None:
    target = AGENT_TARGETS[agent]
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink() or target.exists():
        if target.is_symlink():
            target.unlink()
        elif copy_mode:
            shutil.rmtree(target)
        else:
            print(f"[{agent}] Already configured at {target.relative_to(REPO_ROOT)}")
            return

    if copy_mode:
        shutil.copytree(SKILLS_SRC, target)
        print(f"[{agent}] Copied skills to {target.relative_to(REPO_ROOT)}")
    else:
        rel = Path("..") / "skills"
        target.symlink_to(rel)
        print(f"[{agent}] Linked {target.relative_to(REPO_ROOT)} -> {rel}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Configure AI coding agent skill discovery.")
    parser.add_argument("--list", action="store_true", help="List all bundled skills")
    parser.add_argument("--agent", default="claude,antigravity", help="Comma-separated agent list or 'all'")
    parser.add_argument("--copy", action="store_true", help="Copy files instead of symlinking (recommended on Windows)")
    args = parser.parse_args()

    if args.list:
        list_skills()
        return

    agents = list(AGENT_TARGETS.keys()) if args.agent == "all" else [a.strip().lower() for a in args.agent.split(",") if a.strip()]
    for agent in agents:
        if agent not in AGENT_TARGETS:
            raise SystemExit(f"Unknown agent '{agent}'. Choose from: {', '.join(AGENT_TARGETS)}")
        install_for_agent(agent, copy_mode=args.copy)


if __name__ == "__main__":
    main()
