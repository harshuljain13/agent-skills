#!/usr/bin/env bash
# Quick installer for skill-installer CLI
# Usage: curl -fsSL <url>/install.sh | bash
#    or: bash install.sh

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing skill-installer..."

# Check Python
if ! command -v python3 &>/dev/null; then
  echo "Error: python3 is required" >&2
  exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED="3.10"
if [ "$(printf '%s\n' "$REQUIRED" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED" ]; then
  echo "Error: Python $REQUIRED+ required (found $PYTHON_VERSION)" >&2
  exit 1
fi

# Install with pip (prefer pipx for isolation)
if command -v pipx &>/dev/null; then
  echo "Installing via pipx..."
  pipx install "$REPO_DIR" --force
else
  echo "Installing via pip (consider installing pipx for isolated install)..."
  pip install --user --break-system-packages "$REPO_DIR" 2>/dev/null \
    || pip install --user "$REPO_DIR"
fi

echo ""
echo "✓ Installed. Run: skills --help"
echo ""
echo "Quick start:"
echo "  skills config set skills-dir ~/path/to/your/skills"
echo "  skills list"
echo "  skills install --platform claude"
