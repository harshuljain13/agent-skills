"""Continue.dev platform adapter.

Installs skills as .continue/prompts/<slug>.prompt (project-scoped).

Format:
  name: <skill-name>
  description: <description>
  ---
  <system>
  <body>
  </system>
"""

from __future__ import annotations

from pathlib import Path

from skills_cli.platforms.base import InstallResult, InstallScope, Platform
from skills_cli.skill import Skill

_TEMPLATE = """\
name: {name}
description: {description}
---
<system>
{body}
</system>
"""


class ContinuePlatform(Platform):
    name = "Continue.dev"
    id = "continue"
    supports_global = False

    def install_path(self, skill: Skill) -> Path:
        return Path.cwd() / ".continue" / "prompts" / f"{skill.slug}.prompt"

    def is_installed(self, skill: Skill) -> bool:
        return self.install_path(skill).exists()

    def install(self, skill: Skill) -> InstallResult:
        dest = self.install_path(skill)
        content = _TEMPLATE.format(
            name=skill.slug,
            description=skill.description_short(200),
            body=skill.body,
        )
        try:
            self._write(dest, content)
            return self._ok(skill, dest)
        except Exception as exc:
            return self._err(skill, str(exc))
