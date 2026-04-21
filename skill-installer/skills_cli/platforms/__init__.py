from skills_cli.platforms.claude import ClaudePlatform
from skills_cli.platforms.cursor import CursorPlatform
from skills_cli.platforms.windsurf import WindsurfPlatform
from skills_cli.platforms.copilot import CopilotPlatform
from skills_cli.platforms.continue_dev import ContinuePlatform
from skills_cli.platforms.notion import NotionPlatform
from skills_cli.platforms.base import InstallScope

PLATFORM_REGISTRY: dict[str, type] = {
    "claude":    ClaudePlatform,
    "cursor":    CursorPlatform,
    "windsurf":  WindsurfPlatform,
    "copilot":   CopilotPlatform,
    "continue":  ContinuePlatform,
    "notion":    NotionPlatform,
}

ALL_PLATFORM_IDS = list(PLATFORM_REGISTRY.keys())
