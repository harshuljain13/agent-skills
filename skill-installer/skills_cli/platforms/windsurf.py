"""Windsurf platform adapter.

Installs skills as .windsurf/rules/<slug>.md (project-scoped only).

Frontmatter:
  trigger      — always_on | manual | model_decision | glob
  globs        — required when trigger=glob
  description  — shown to model when trigger=model_decision
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from skills_cli.platforms.base import InstallResult, InstallScope, Platform
from skills_cli.skill import Skill

TriggerMode = Literal["always_on", "manual", "model_decision", "glob"]

_TEMPLATE = """\
---
trigger: {trigger}
description: {description}
{globs_line}
---

{body}
"""


class WindsurfPlatform(Platform):
    name = "Windsurf"
    id = "windsurf"
    supports_global = False

    def __init__(
        self,
        scope: InstallScope = InstallScope.PROJECT,
        trigger: TriggerMode = "model_decision",
        globs: str = "",
        **kwargs,
    ):
        super().__init__(scope)
        self.trigger = trigger
        self.globs = globs

    def install_path(self, skill: Skill) -> Path:
        return Path.cwd() / ".windsurf" / "rules" / f"{skill.slug}.md"

    def is_installed(self, skill: Skill) -> bool:
        return self.install_path(skill).exists()

    def install(self, skill: Skill) -> InstallResult:
        dest = self.install_path(skill)
        globs_line = f"globs: {self.globs}" if self.trigger == "glob" and self.globs else ""
        content = _TEMPLATE.format(
            trigger=self.trigger,
            description=skill.description_short(120),
            globs_line=globs_line,
            body=skill.body,
        ).replace("\n\n\n", "\n\n")  # clean up empty globs line
        try:
            self._write(dest, content)
            return self._ok(skill, dest)
        except Exception as exc:
            return self._err(skill, str(exc))
