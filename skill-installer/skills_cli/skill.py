"""Skill model — reads and parses a SKILL.md file."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class Skill:
    name: str
    description: str
    body: str           # everything after the frontmatter
    source_path: Path   # path to the SKILL.md file
    references: list[Path] = field(default_factory=list)  # files in references/

    # ------------------------------------------------------------------ #
    # Construction                                                         #
    # ------------------------------------------------------------------ #

    @classmethod
    def from_path(cls, skill_dir: Path) -> "Skill":
        """Load a skill from a directory containing SKILL.md."""
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            raise FileNotFoundError(f"No SKILL.md found in {skill_dir}")

        raw = skill_md.read_text(encoding="utf-8")
        frontmatter, body = cls._parse(raw)

        name = frontmatter.get("name") or skill_dir.name
        description = frontmatter.get("description", "").strip()

        references: list[Path] = []
        ref_dir = skill_dir / "references"
        if ref_dir.exists():
            references = sorted(ref_dir.iterdir())

        return cls(
            name=name,
            description=description,
            body=body.strip(),
            source_path=skill_md,
            references=references,
        )

    @staticmethod
    def _parse(raw: str) -> tuple[dict, str]:
        """Split YAML frontmatter from body. Returns (frontmatter_dict, body)."""
        pattern = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
        match = pattern.match(raw)
        if not match:
            return {}, raw
        frontmatter = yaml.safe_load(match.group(1)) or {}
        body = raw[match.end():]
        return frontmatter, body

    # ------------------------------------------------------------------ #
    # Helpers                                                              #
    # ------------------------------------------------------------------ #

    @property
    def slug(self) -> str:
        """URL/filename-safe version of the name."""
        return re.sub(r"[^a-z0-9-]", "-", self.name.lower()).strip("-")

    def description_short(self, max_len: int = 80) -> str:
        """First line of description, truncated."""
        first = self.description.split("\n")[0].strip()
        return first[:max_len] + ("…" if len(first) > max_len else "")


def discover_skills(skills_dir: Path) -> list[Skill]:
    """Find all valid skill directories under skills_dir."""
    skills: list[Skill] = []
    if not skills_dir.exists():
        return skills
    def scan(directory: Path, depth: int) -> None:
        for entry in sorted(directory.iterdir()):
            if not entry.is_dir():
                continue
            if (entry / "SKILL.md").exists():
                try:
                    skills.append(Skill.from_path(entry))
                except Exception as exc:
                    print(f"[warn] Skipping {entry.name}: {exc}")
            elif depth < 2:
                # grouping folder (e.g. skills/research/) — look one level deeper
                scan(entry, depth + 1)

    scan(skills_dir, 0)
    return skills
