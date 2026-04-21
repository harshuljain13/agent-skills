"""Cursor platform adapter.

Installs skills as .cursor/rules/<slug>.mdc (project-scoped only).

MDC frontmatter:
  description  — shown to agent to decide if rule applies
  globs        — file patterns for auto-apply (empty = agent-decides)
  alwaysApply  — if true, included in every session
"""

from __future__ import annotations

from pathlib import Path

from skills_cli.platforms.base import InstallResult, InstallScope, Platform
from skills_cli.skill import Skill


_TEMPLATE = """\
---
description: {description}
globs: {globs}
alwaysApply: {always_apply}
---

{body}
"""


class CursorPlatform(Platform):
    name = "Cursor"
    id = "cursor"
    supports_global = False  # Cursor rules are always project-scoped

    def __init__(
        self,
        scope: InstallScope = InstallScope.PROJECT,
        always_apply: bool = False,
        globs: str = "",
        **kwargs,
    ):
        super().__init__(scope)
        self.always_apply = always_apply
        self.globs = globs

    def install_path(self, skill: Skill) -> Path:
        return Path.cwd() / ".cursor" / "rules" / f"{skill.slug}.mdc"

    def is_installed(self, skill: Skill) -> bool:
        return self.install_path(skill).exists()

    def install(self, skill: Skill) -> InstallResult:
        dest = self.install_path(skill)
        # One-liner description for the agent to parse quickly
        description = skill.description_short(120)
        content = _TEMPLATE.format(
            description=description,
            globs=self.globs or '""',
            always_apply=str(self.always_apply).lower(),
            body=skill.body,
        )
        try:
            self._write(dest, content)
            return self._ok(skill, dest)
        except Exception as exc:
            return self._err(skill, str(exc))
