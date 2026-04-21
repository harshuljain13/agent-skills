"""Abstract base class for platform adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from skills_cli.skill import Skill


class InstallScope(str, Enum):
    GLOBAL = "global"
    PROJECT = "project"


@dataclass
class InstallResult:
    platform: str
    skill: str
    success: bool
    path: Path | None = None
    message: str = ""


class Platform(ABC):
    """Base class for all platform adapters."""

    name: str           # display name, e.g. "Claude Code"
    id: str             # CLI identifier, e.g. "claude"
    supports_global: bool = True
    supports_project: bool = True

    def __init__(self, scope: InstallScope = InstallScope.GLOBAL, **kwargs):
        self.scope = scope

    # ------------------------------------------------------------------ #
    # Abstract interface                                                   #
    # ------------------------------------------------------------------ #

    @abstractmethod
    def install(self, skill: Skill) -> InstallResult:
        """Install a single skill. Returns result with success/path/message."""
        ...

    @abstractmethod
    def is_installed(self, skill: Skill) -> bool:
        """Return True if the skill is already installed."""
        ...

    @abstractmethod
    def install_path(self, skill: Skill) -> Path:
        """Return where this skill would be installed."""
        ...

    # ------------------------------------------------------------------ #
    # Shared helpers                                                       #
    # ------------------------------------------------------------------ #

    def _write(self, path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _ok(self, skill: Skill, path: Path, msg: str = "") -> InstallResult:
        return InstallResult(self.id, skill.name, True, path, msg or f"Installed to {path}")

    def _err(self, skill: Skill, msg: str) -> InstallResult:
        return InstallResult(self.id, skill.name, False, None, msg)
