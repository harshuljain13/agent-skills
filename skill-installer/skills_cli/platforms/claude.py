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

            # Copy references/ folder if present
            ref_src = skill.source_path.parent / "references"
            if ref_src.exists():
                ref_dst = dest.parent / "references"
                if ref_dst.exists():
                    shutil.rmtree(ref_dst)
                shutil.copytree(ref_src, ref_dst)

            return self._ok(skill, dest)
        except Exception as exc:
            return self._err(skill, str(exc))
