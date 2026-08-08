#!/usr/bin/env bash
# Compile a proposal .tex to PDF with tectonic and render each page to a PNG for visual
# review. Usage: bash build.sh <path/to/proposal.tex> [dpi]
#
# Why render PNGs: the whole point of a PDF deliverable is that it looks right. After
# building, Read the *-page-*.png files and check headings are title case, nothing
# overflows, and there is no orphaned near-empty last page. Clean up the PNGs when done.
set -euo pipefail

TEX="${1:?usage: build.sh <file.tex> [dpi]}"
DPI="${2:-130}"

DIR="$(cd "$(dirname "$TEX")" && pwd)"
BASE="$(basename "${TEX%.tex}")"
cd "$DIR"

if ! command -v tectonic >/dev/null 2>&1; then
  echo "ERROR: tectonic not found. Install once with:  brew install tectonic" >&2
  echo "(tectonic is a single self-contained LaTeX engine; no multi-GB MacTeX needed.)" >&2
  exit 1
fi

echo ">> Compiling $BASE.tex ..."
tectonic "$BASE.tex"

if command -v pdfinfo >/dev/null 2>&1; then
  PAGES="$(pdfinfo "$BASE.pdf" | awk '/^Pages:/ {print $2}')"
  echo ">> $BASE.pdf built — $PAGES page(s)."
else
  echo ">> $BASE.pdf built."
fi

if command -v pdftoppm >/dev/null 2>&1; then
  # Remove any stale renders first (glob-safe under bash).
  find . -maxdepth 1 -name "${BASE}-page-*.png" -delete 2>/dev/null || true
  pdftoppm -png -r "$DPI" "$BASE.pdf" "${BASE}-page"
  echo ">> Rendered pages:"
  ls "${BASE}"-page-*.png
  echo ">> Read these PNGs to verify layout, then delete them when satisfied."
else
  echo ">> NOTE: pdftoppm not found (brew install poppler) — skipped PNG render." >&2
fi
