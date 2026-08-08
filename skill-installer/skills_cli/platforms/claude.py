"""Claude Code / Cowork platform adapter.

Installs skills to:
  global  → ~/.claude/skills/<slug>/SKILL.md
  project → ./.claude/skills/<slug>/SKILL.md
"""

from __future__ import annotations

import shutil
from pathlib import Path

from skills_cli.platforms.base import InstallResult, InstallScope, Platform
from skills_cli.skill import Skill


class ClaudePlatform(Platform):
    name = "Claude Code"
    id = "claude"

    def install_path(self, skill: Skill) -> Path:
        base = (
            Path.home() / ".claude" / "skills"
            if self.scope == InstallScope.GLOBAL
            else Path.cwd() / ".claude" / "skills"
        )
        return base / skill.slug / "SKILL.md"

    def is_installed(self, skill: Skill) -> bool:
        return self.install_path(skill).exists()

    def install(self, skill: Skill) -> InstallResult:
        dest = self.install_path(skill)
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Copy SKILL.md verbatim — format is already correct
            shutil.copy2(skill.source_path, dest)

            # Copy bundled resource folders if present. These are the three
            # standard skill resource dirs; without them a skill that references
            # a bundled template or script would be broken after install.
            for sub in ("references", "assets", "scripts"):
                sub_src = skill.source_path.parent / sub
                if sub_src.exists():
                    sub_dst = dest.parent / sub
                    if sub_dst.exists():
                        shutil.rmtree(sub_dst)
                    shutil.copytree(sub_src, sub_dst)  # copy2 preserves exec bit

            return self._ok(skill, dest)
        except Exception as exc:
            return self._err(skill, str(exc))
