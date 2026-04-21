"""skill-installer CLI — install agent skills across AI platforms."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.table import Table
from rich import box

from skills_cli import config as cfg
from skills_cli.platforms import PLATFORM_REGISTRY, ALL_PLATFORM_IDS, InstallScope
from skills_cli.skill import Skill, discover_skills

app = typer.Typer(
    name="skills",
    help="Install agent skills across AI platforms (Claude, Cursor, Windsurf, Copilot, Continue, Notion).",
    add_completion=False,
    rich_markup_mode="rich",
)
console = Console()


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _skills_dir() -> Path:
    return Path(cfg.get("skills_dir")).expanduser()


def _load_skills(skill_filter: list[str] | None = None) -> list[Skill]:
    skills = discover_skills(_skills_dir())
    if not skills:
        console.print(f"[yellow]No skills found in {_skills_dir()}[/yellow]")
        console.print(f"[dim]Set with: skills config set skills-dir <path>[/dim]")
        raise typer.Exit(1)
    if skill_filter:
        matched = [s for s in skills if s.slug in skill_filter or s.name in skill_filter]
        missing = set(skill_filter) - {s.slug for s in matched} - {s.name for s in matched}
        if missing:
            console.print(f"[red]Unknown skills: {', '.join(missing)}[/red]")
            console.print(f"Available: {', '.join(s.slug for s in skills)}")
            raise typer.Exit(1)
        return matched
    return skills


def _build_platform(platform_id: str, scope: InstallScope, **kwargs):
    cls = PLATFORM_REGISTRY.get(platform_id)
    if not cls:
        console.print(f"[red]Unknown platform: {platform_id}[/red]")
        console.print(f"Available: {', '.join(ALL_PLATFORM_IDS)}")
        raise typer.Exit(1)

    # Inject Notion creds from config if not provided
    if platform_id == "notion":
        kwargs.setdefault("token", cfg.get("notion_token") or os.environ.get("NOTION_TOKEN", ""))
        kwargs.setdefault("parent_id", cfg.get("notion_parent_id") or os.environ.get("NOTION_PARENT_ID", ""))

    return cls(scope=scope, **kwargs)


# ──────────────────────────────────────────────────────────────────────────────
# Commands
# ──────────────────────────────────────────────────────────────────────────────

@app.command("list")
def list_skills(
    platform: Annotated[
        Optional[str],
        typer.Option("--platform", "-p", help="Check install status for this platform"),
    ] = None,
):
    """List all available skills and their install status."""
    skills = discover_skills(_skills_dir())
    if not skills:
        console.print(f"[yellow]No skills found in {_skills_dir()}[/yellow]")
        return

    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("Skill", style="bold")
    table.add_column("Description")

    if platform:
        platform_obj = _build_platform(platform, InstallScope.GLOBAL)
        table.add_column(platform, justify="center")
        for skill in skills:
            installed = "✓" if platform_obj.is_installed(skill) else "·"
            color = "green" if installed == "✓" else "dim"
            table.add_row(skill.slug, skill.description_short(60), f"[{color}]{installed}[/{color}]")
    else:
        for skill in skills:
            table.add_row(skill.slug, skill.description_short(70))

    console.print(table)
    console.print(f"\n[dim]Skills dir: {_skills_dir()}[/dim]")


@app.command("install")
def install(
    skills_arg: Annotated[
        Optional[list[str]],
        typer.Argument(help="Skills to install (default: all)"),
    ] = None,
    platform: Annotated[
        Optional[list[str]],
        typer.Option("--platform", "-p", help="Target platform(s). Repeat for multiple. Default: all"),
    ] = None,
    scope: Annotated[
        InstallScope,
        typer.Option("--scope", "-s", help="global (~/.claude) or project (./.claude)"),
    ] = InstallScope.GLOBAL,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", "-n", help="Show what would be installed without doing it"),
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Overwrite existing installations"),
    ] = False,
):
    """Install skills to one or more AI platforms.

    Examples:

      skills install                          # all skills → all platforms
      skills install notion eb1a-judging      # specific skills → all platforms
      skills install -p claude -p cursor      # all skills → Claude + Cursor
      skills install notion -p claude --scope project
      skills install --dry-run                # preview only
    """
    target_platforms = platform or ALL_PLATFORM_IDS
    skills = _load_skills(skills_arg)

    if dry_run:
        console.print("[bold yellow]Dry run — nothing will be written[/bold yellow]\n")

    results_by_platform: dict[str, list] = {}

    for pid in target_platforms:
        platform_obj = _build_platform(pid, scope)
        results_by_platform[pid] = []

        for skill in skills:
            if not force and not dry_run and platform_obj.is_installed(skill):
                results_by_platform[pid].append((skill.name, "skip", str(platform_obj.install_path(skill))))
                continue

            if dry_run:
                path = platform_obj.install_path(skill)
                results_by_platform[pid].append((skill.name, "would install", str(path)))
                continue

            result = platform_obj.install(skill)
            status = "ok" if result.success else "error"
            results_by_platform[pid].append((skill.name, status, result.message))

    # ── Print results ──────────────────────────────────────────────────────
    table = Table(box=box.SIMPLE_HEAD, show_header=True, header_style="bold")
    table.add_column("Platform", style="bold cyan", no_wrap=True)
    table.add_column("Skill")
    table.add_column("Status")
    table.add_column("Path / Message", overflow="fold")

    status_style = {
        "ok":            "green",
        "skip":          "dim",
        "would install": "yellow",
        "error":         "red",
    }

    for pid, rows in results_by_platform.items():
        for skill_name, status, message in rows:
            color = status_style.get(status, "white")
            table.add_row(pid, skill_name, f"[{color}]{status}[/{color}]", message)

    console.print(table)

    errors = sum(1 for rows in results_by_platform.values() for _, s, _ in rows if s == "error")
    if errors:
        raise typer.Exit(1)


@app.command("status")
def status(
    scope: Annotated[
        InstallScope,
        typer.Option("--scope", "-s"),
    ] = InstallScope.GLOBAL,
):
    """Show installation status of all skills across all platforms."""
    skills = discover_skills(_skills_dir())
    if not skills:
        console.print(f"[yellow]No skills found in {_skills_dir()}[/yellow]")
        return

    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("Skill", style="bold")
    for pid in ALL_PLATFORM_IDS:
        table.add_column(pid.capitalize(), justify="center")

    platforms = {pid: _build_platform(pid, scope) for pid in ALL_PLATFORM_IDS}

    for skill in skills:
        row = [skill.slug]
        for pid in ALL_PLATFORM_IDS:
            try:
                installed = platforms[pid].is_installed(skill)
                row.append("[green]✓[/green]" if installed else "[dim]·[/dim]")
            except Exception:
                row.append("[red]?[/red]")
        table.add_row(*row)

    console.print(table)


@app.command("config")
def config_cmd(
    action: Annotated[str, typer.Argument(help="get | set | show")],
    key: Annotated[Optional[str], typer.Argument(help="Config key")] = None,
    value: Annotated[Optional[str], typer.Argument(help="Config value (for set)")] = None,
):
    """Manage configuration.

    Examples:

      skills config show
      skills config set skills-dir ~/my-repo/skills
      skills config set notion-token secret_abc123
      skills config set notion-parent-id 1b4e2e4aacb4800580fccf20358a0c61
      skills config get skills-dir
    """
    if action == "show":
        current = cfg.load()
        table = Table(box=box.SIMPLE, show_header=False)
        table.add_column("Key", style="bold cyan")
        table.add_column("Value")
        for k, v in current.items():
            display_v = ("*" * 8 + str(v)[-4:]) if ("token" in k and v) else str(v)
            table.add_row(k, display_v)
        console.print(table)
        console.print(f"\n[dim]Config file: {cfg.CONFIG_PATH}[/dim]")

    elif action == "set":
        if not key or value is None:
            console.print("[red]Usage: skills config set <key> <value>[/red]")
            raise typer.Exit(1)
        cfg.set_value(key.replace("-", "_"), value)
        console.print(f"[green]✓[/green] Set {key} = {'[hidden]' if 'token' in key else value}")

    elif action == "get":
        if not key:
            console.print("[red]Usage: skills config get <key>[/red]")
            raise typer.Exit(1)
        val = cfg.get(key.replace("-", "_"))
        console.print(val or "[dim](not set)[/dim]")

    else:
        console.print(f"[red]Unknown action: {action}. Use get | set | show[/red]")
        raise typer.Exit(1)


# ──────────────────────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app()
