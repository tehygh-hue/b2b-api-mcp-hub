# novel20-v1.0.0 — Free open-source releases

Publisher hub for the four free, verified releases from the novel_20 line. The files are attached to the GitHub Release **novel20-v1.0.0**:

**Release page:** https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/tag/novel20-v1.0.0

| Asset | Version | Size | License | Direct download |
| --- | --- | ---: | --- | --- |
| AI Coding Bugfix Sample (dataset) | 1.0 | 61,074 B | CC-BY-4.0 | [ai_coding_bugfix_sample.jsonl](https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/ai_coding_bugfix_sample.jsonl) |
| Dataset validation report | 1.0 | 7,086 B | CC-BY-4.0 | [validation_report.md](https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/validation_report.md) |
| JSON Diff Lens (VS Code extension) | 0.1.0 | 34,733 B | MIT | [json-diff-lens-0.1.0.vsix](https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/json-diff-lens-0.1.0.vsix) |
| Daily Metrics Note (Obsidian plugin) | 1.0.0 | 15,708 B | MIT | [obsidian-daily-metrics-note-1.0.0.zip](https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/obsidian-daily-metrics-note-1.0.0.zip) |
| Discord Alert Bot (self-hosted) | 1.0.0 | 54,404 B | MIT | [discord-alert-bot-1.0.0.zip](https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/discord-alert-bot-1.0.0.zip) |
| Checksums | — | — | — | [SHA256SUMS.txt](https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/SHA256SUMS.txt) |

Full release notes: [`release_notes.md`](./release_notes.md) (the same text is on the release page).

## What each release is

1. **AI Coding Bugfix Sample** — 50 verified bug → fix pairs (25 Python + 25 JavaScript), 182 executable assertions, 50/50 verified (`buggy_result == FAIL` → `fixed_result == PASS`), 49 categories. CC-BY-4.0.
2. **JSON Diff Lens** — VS Code extension that turns "Copy as cURL" into a masked cURL, redacts JSON / YAML / `.env` secrets, diffs two `.env` files without showing values, and scans a document for secret-like material. 5 commands, 3 settings, 2 keybindings, 48 unit tests, zero network calls.
3. **Daily Metrics Note** — Obsidian plugin that aggregates numbers you already write in your daily note (frontmatter or inline bullets) over 7 / 30 / 90-day windows into a styled dashboard note: KPI cards, a spending card with sparkline, and a habit streak table. 22 unit tests, 100% local.
4. **Discord Alert Bot** — self-hosted Discord bot (Node 22+, discord.js 14, `node:sqlite`) that watches RSS feeds, GitHub Releases and web pages, and posts a 3-line summary per alert. Dockerfile + docker-compose + systemd unit + 55 tests + offline dry-run.

## Quick install

```bash
gh release download novel20-v1.0.0 -R tehygh-hue/b2b-api-mcp-hub
sha256sum -c SHA256SUMS.txt

code --install-extension json-diff-lens-0.1.0.vsix                       # VS Code
unzip obsidian-daily-metrics-note-1.0.0.zip -d "<vault>/.obsidian/plugins/"   # Obsidian
unzip discord-alert-bot-1.0.0.zip && cd discord-alert-bot && cp .env.example .env && docker compose up -d --build
```

## Republishing (one-click)

The release is published from this hub repository's release tag. Re-running the script is safe — it edits the release, then re-uploads assets with `--clobber`:

```bash
bash publish_novel20_release.sh <assets_dir>
```

- `assets_dir` holds the five files above plus `SHA256SUMS.txt` (built by `build_assets.py` in the novel_20 workspace).
- Needs an authenticated `gh` CLI with `contents: write` on `tehygh-hue/b2b-api-mcp-hub`.
- Env overrides: `REPO`, `TAG`, `TITLE`, `ASSETS_DIR`, `NOTES`.

## Files in this folder

| File | Purpose |
| --- | --- |
| `README.md` | This index |
| `release_notes.md` | Release body (also on the release page) |
| `publish_novel20_release.sh` | One-click / idempotent release create + asset upload script |
