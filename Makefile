.PHONY: install install-dev reinstall list status clean help

SKILLS_DIR := $(shell pwd)/skills

help:
	@echo "Usage:"
	@echo "  make install       Install CLI and configure skills dir"
	@echo "  make install-dev   Install CLI in editable/dev mode"
	@echo "  make reinstall     Force reinstall all skills to Claude"
	@echo "  make list          List all available skills"
	@echo "  make status        Show install status across all platforms"
	@echo "  make clean         Remove Python build artifacts"

install:
	cd skill-installer && pipx install . --force
	skills config set skills-dir $(SKILLS_DIR)
	@echo ""
	@echo "✓ Done. Run: skills list"

install-dev:
	cd skill-installer && pip install -e .
	skills config set skills-dir $(SKILLS_DIR)
	@echo ""
	@echo "✓ Done. Run: skills list"

reinstall:
	skills install --platform claude --force

list:
	skills list

status:
	skills status

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✓ Cleaned"
