#!/usr/bin/env bash
# One-click (idempotent) publisher for the novel20-v1.0.0 GitHub Release.
#
#   bash publish_novel20_release.sh [assets_dir]
#
# - Creates the tag/release on tehygh-hue/b2b-api-mcp-hub if it does not exist.
# - Uploads every file in assets_dir (--clobber, so re-running is safe).
# - Env overrides: REPO, TAG, TITLE, ASSETS_DIR, NOTES.
set -euo pipefail

REPO="${REPO:-tehygh-hue/b2b-api-mcp-hub}"
TAG="${TAG:-novel20-v1.0.0}"
TITLE="${TITLE:-novel20-v1.0.0 — Free open-source releases: AI coding bugfix dataset, VS Code JSON Diff Lens, Obsidian Daily Metrics Note, Discord Alert Bot}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ASSETS_DIR="${1:-${ASSETS_DIR:-$HERE/assets}}"
NOTES="${NOTES:-$HERE/release_notes.md}"

command -v gh >/dev/null 2>&1 || { echo "gh CLI not found" >&2; exit 1; }
[ -f "$NOTES" ] || { echo "release notes not found: $NOTES" >&2; exit 1; }
[ -d "$ASSETS_DIR" ] || { echo "assets dir not found: $ASSETS_DIR (pass it as \$1 or set ASSETS_DIR)" >&2; exit 1; }

# Rebuild the asset folder from the source tree when the builder sits next to this script.
if [ -f "$HERE/build_assets.py" ]; then
  python3 "$HERE/build_assets.py"
fi

if gh release view "$TAG" -R "$REPO" >/dev/null 2>&1; then
  gh release edit "$TAG" -R "$REPO" --title "$TITLE" --notes-file "$NOTES"
else
  gh release create "$TAG" -R "$REPO" --target main --title "$TITLE" --notes-file "$NOTES"
fi

mapfile -t FILES < <(find "$ASSETS_DIR" -maxdepth 1 -type f ! -name 'SHA256SUMS.txt' | sort)
gh release upload "$TAG" "${FILES[@]}" -R "$REPO" --clobber
if [ -f "$ASSETS_DIR/SHA256SUMS.txt" ]; then
  gh release upload "$TAG" "$ASSETS_DIR/SHA256SUMS.txt" -R "$REPO" --clobber
fi

gh release view "$TAG" -R "$REPO" --json url,tagName,publishedAt,assets \
  --jq '{url, tagName, publishedAt, assets: [.assets[].name]}'
