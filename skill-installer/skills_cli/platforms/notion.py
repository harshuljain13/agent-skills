"""Notion platform adapter.

Creates one Notion page per skill inside a target database or parent page.
Requires NOTION_TOKEN and NOTION_PARENT_ID env vars (or config).

Uses the Notion REST API directly (no SDK dependency).
"""

from __future__ import annotations

import os
from pathlib import Path

import requests

from skills_cli.platforms.base import InstallResult, InstallScope, Platform
from skills_cli.skill import Skill

NOTION_API = "https://api.notion.com/v1"
NOTION_VERSION = "2022-06-28"


def _headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }


def _md_to_blocks(text: str) -> list[dict]:
    """Convert Markdown text to Notion block objects (best-effort)."""
    blocks: list[dict] = []
    for line in text.splitlines():
        if line.startswith("## "):
            blocks.append(_heading(2, line[3:]))
        elif line.startswith("### "):
            blocks.append(_heading(3, line[4:]))
        elif line.startswith("# "):
            blocks.append(_heading(1, line[2:]))
        elif line.startswith("- ") or line.startswith("* "):
            blocks.append(_bullet(line[2:]))
        elif line.startswith("```"):
            pass  # skip code fence markers; code blocks handled below
        else:
            blocks.append(_paragraph(line))
    return blocks


def _rich(text: str) -> list[dict]:
    return [{"type": "text", "text": {"content": text[:2000]}}]


def _heading(level: int, text: str) -> dict:
    key = f"heading_{level}"
    return {key: {"rich_text": _rich(text)}, "type": key, "object": "block"}


def _paragraph(text: str) -> dict:
    return {"paragraph": {"rich_text": _rich(text)}, "type": "paragraph", "object": "block"}


def _bullet(text: str) -> dict:
    return {
        "bulleted_list_item": {"rich_text": _rich(text)},
        "type": "bulleted_list_item",
        "object": "block",
    }


class NotionPlatform(Platform):
    name = "Notion"
    id = "notion"
    supports_global = False
    supports_project = False  # not file-based

    def __init__(
        self,
        scope: InstallScope = InstallScope.PROJECT,
        token: str | None = None,
        parent_id: str | None = None,
        **kwargs,
    ):
        super().__init__(scope)
        self.token = token or os.environ.get("NOTION_TOKEN", "")
        self.parent_id = parent_id or os.environ.get("NOTION_PARENT_ID", "")

    def install_path(self, skill: Skill) -> Path:
        # Notion has no local path — return a placeholder
        return Path(f"notion://{self.parent_id}/{skill.slug}")

    def is_installed(self, skill: Skill) -> bool:
        """Search Notion for an existing page with this skill name."""
        if not self.token or not self.parent_id:
            return False
        resp = requests.post(
            f"{NOTION_API}/search",
            headers=_headers(self.token),
            json={"query": skill.name, "filter": {"value": "page", "property": "object"}},
            timeout=10,
        )
        if not resp.ok:
            return False
        results = resp.json().get("results", [])
        for page in results:
            title_prop = page.get("properties", {}).get("title", {})
            for rt in title_prop.get("title", []):
                if rt.get("plain_text", "").strip() == skill.name:
                    return True
        return False

    def install(self, skill: Skill) -> InstallResult:
        if not self.token:
            return self._err(skill, "NOTION_TOKEN not set. Export it or run: skills config set notion-token <token>")
        if not self.parent_id:
            return self._err(skill, "NOTION_PARENT_ID not set. Export it or run: skills config set notion-parent-id <id>")

        blocks = _md_to_blocks(skill.body)
        # Notion API max 100 blocks per request
        blocks = blocks[:100]

        # Determine parent type (database vs page) by trying to detect UUID pattern
        parent_id_clean = self.parent_id.replace("-", "")
        if len(parent_id_clean) == 32:
            # Could be database or page — try database first
            parent = {"database_id": self.parent_id}
            properties = {
                "Name": {"title": [{"text": {"content": skill.name}}]}
            }
        else:
            parent = {"page_id": self.parent_id}
            properties = {
                "title": [{"text": {"content": skill.name}}]
            }

        payload = {
            "parent": parent,
            "properties": properties,
            "children": blocks,
        }

        try:
            resp = requests.post(
                f"{NOTION_API}/pages",
                headers=_headers(self.token),
                json=payload,
                timeout=15,
            )
            if resp.ok:
                page_url = resp.json().get("url", "")
                return self._ok(skill, Path(page_url), f"Created Notion page: {page_url}")
            else:
                return self._err(skill, f"Notion API error {resp.status_code}: {resp.text[:200]}")
        except requests.RequestException as exc:
            return self._err(skill, f"Network error: {exc}")
