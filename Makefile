.PHONY: install install-dev reinstall list status clean help \
        install-claude install-cursor install-windsurf install-copilot install-continue install-notion

SKILLS_DIR := $(shell pwd)/skills

help:
	@echo "Usage:"
	@echo ""
	@echo "  Setup:"
	@echo "    make install          Install CLI via pipx + configure skills dir"
	@echo "    make install-dev      Install CLI in editable/dev mode via pip"
	@echo ""
	@echo "  Install skills per platform:"
	@echo "    make install-claude   → ~/.claude/skills/ (global)"
	@echo "    make install-cursor   → .cursor/rules/ (current project)"
	@echo "    make install-windsurf → .windsurf/rules/ (current project)"
	@echo "    make install-copilot  → .github/instructions/"
	@echo "    make install-continue → .continue/prompts/"
	@echo "    make install-notion   → Notion (requires NOTION_TOKEN + NOTION_PARENT_ID)"
	@echo ""
	@echo "  Install all platforms:"
	@echo "    make reinstall        Force reinstall to all platforms"
	@echo ""
	@echo "  Info:"
	@echo "    make list             List available skills"
	@echo "    make status           Show install status across all platforms"
	@echo "    make clean            Remove Python build artifacts"

# ── Setup ─────────────────────────────────────────────────────────────────────

install:
	cd skill-installer && pipx install . --force
	skills config set skills-dir $(SKILLS_DIR)
	@echo ""
	@echo "✓ Done. Run: make list"

install-dev:
	cd skill-installer && pip install -e .
	skills config set skills-dir $(SKILLS_DIR)
	@echo ""
	@echo "✓ Done. Run: make list"

# ── Per-platform installs ──────────────────────────────────────────────────────

install-claude:
	skills install --platform claude --force

install-cursor:
	skills install --platform cursor --force

install-windsurf:
	skills install --platform windsurf --force

install-copilot:
	skills install --platform copilot --force

install-continue:
	skills install --platform continue --force

install-notion:
	skills install --platform notion --force

# ── All platforms ──────────────────────────────────────────────────────────────

reinstall:
	skills install --force

# ── Info ───────────────────────────────────────────────────────────────────────

list:
	skills list

status:
	skills status

# ── Cleanup ────────────────────────────────────────────────────────────────────

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✓ Cleaned"