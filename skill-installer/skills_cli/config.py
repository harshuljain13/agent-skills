"""Config management — stored at ~/.config/skill-installer/config.yaml"""

from __future__ import annotations

from pathlib import Path

import yaml

_CONFIG_PATH = Path.home() / ".config" / "skill-installer" / "config.yaml"

_DEFAULTS: dict = {
    "skills_dir": str(Path.home() / "agent-skills" / "skills"),
    "notion_token": "",
    "notion_parent_id": "",
}


def load() -> dict:
    if _CONFIG_PATH.exists():
        data = yaml.safe_load(_CONFIG_PATH.read_text()) or {}
        return {**_DEFAULTS, **data}
    return dict(_DEFAULTS)


def save(cfg: dict) -> None:
    _CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    _CONFIG_PATH.write_text(yaml.dump(cfg, default_flow_style=False))


def get(key: str, fallback: str = "") -> str:
    return load().get(key, fallback)


def set_value(key: str, value: str) -> None:
    cfg = load()
    cfg[key] = value
    save(cfg)


CONFIG_PATH = _CONFIG_PATH
