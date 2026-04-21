"""GitHub Copilot platform adapter.

Two modes:
  - combined  → appends all skills to .github/copilot-instructions.md
  - per-skill → creates .github/instructions/<slug>.instructions.md per skill
                with applyTo: "**" frontmatter
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from skills_cli.platforms.base import InstallResult, InstallScope, Platform
from skills_cli.skill import Skill

Mode = Literal["combined", "per-skill"]

_PER_SKILL_TEMPLATE = """\
---
description: {description}
applyTo: "{apply_to}"
---

{body}
"""

_COMBINED_SECTION = """\
## {name}

{body}
"""


class CopilotPlatform(Platform):
    name = "GitHub Copilot"
    id = "copilot"
    supports_global = False

    def __init__(
        self,
        scope: InstallScope = InstallScope.PROJECT,
        mode: Mode = "per-skill",
        apply_to: str = "**",
        **kwargs,
    ):
        super().__init__(scope)
        self.mode = mode
        self.apply_to = apply_to

    def install_path(self, skill: Skill) -> Path:
        if self.mode == "combined":
            return Path.cwd() / ".github" / "copilot-instructions.md"
        return Path.cwd() / ".github" / "instructions" / f"{skill.slug}.instructions.md"

    def is_installed(self, skill: Skill) -> bool:
        path = self.install_path(skill)
        if self.mode == "combined":
            if not path.exists():
                return False
            return f"## {skill.name}" in path.read_text(encoding="utf-8")
        return path.exists()

    def install(self, skill: Skill) -> InstallResult:
        try:
            if self.mode == "combined":
                return self._install_combined(skill)
            return self._install_per_skill(skill)
        except Exception as exc:
            return self._err(skill, str(exc))

    def _install_per_skill(self, skill: Skill) -> InstallResult:
        dest = self.install_path(skill)
        content = _PER_SKILL_TEMPLATE.format(
            description=skill.description_short(200),
            apply_to=self.apply_to,
            body=skill.body,
        )
        self._write(dest, content)
        return self._ok(skill, dest)

    def _install_combined(self, skill: Skill) -> InstallResult:
        dest = self.install_path(skill)
        section = _COMBINED_SECTION.format(name=skill.name, body=skill.body)

        if dest.exists():
            existing = dest.read_text(encoding="utf-8")
            # Replace section if it already exists
            import re
            pattern = re.compile(
                rf"^## {re.escape(skill.name)}\n.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
            )
            if pattern.search(existing):
                new_content = pattern.sub(section, existing)
            else:
                new_content = existing.rstrip("\n") + "\n\n" + section
        else:
            new_content = section

        self._write(dest, new_content)
        return self._ok(skill, dest)
