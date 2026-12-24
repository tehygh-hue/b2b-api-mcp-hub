# novel20-v1.0.0 — Free open-source releases (2026-12-24)

Four self-contained, verified releases from the novel_20 line, attached to this release. Every artifact runs locally — no accounts, no servers, no telemetry.

| Asset | Version | Size | License | Summary |
| --- | --- | ---: | --- | --- |
| `ai_coding_bugfix_sample.jsonl` | 1.0 | 61,074 B | CC-BY-4.0 | 50 verified bug → fix pairs (25 Python + 25 JavaScript) — 182 executable assertions, 50/50 verified (buggy FAIL → fixed PASS), 49 categories |
| `validation_report.md` | 1.0 | 7,086 B | CC-BY-4.0 | Per-record validation table (category, buggy error, fixed result) |
| `json-diff-lens-0.1.0.vsix` | 0.1.0 | 34,733 B | MIT | VS Code extension — safe redacted cURL, JSON & `.env` masking (5 commands, 3 settings, 2 keybindings, 48 unit tests) |
| `obsidian-daily-metrics-note-1.0.0.zip` | 1.0.0 | 15,708 B | MIT | Obsidian plugin — local-only KPI / spending / habit dashboard for daily notes (22 unit tests, zero network) |
| `discord-alert-bot-1.0.0.zip` | 1.0.0 | 54,404 B | MIT | Self-hosted Discord alert bot — RSS + GitHub Releases + web-page change, 3-line summaries (Docker + compose + systemd, 55 tests) |
| `SHA256SUMS.txt` | — | — | — | Checksums for the files above |

## Download & install

```bash
# all assets
gh release download novel20-v1.0.0 -R tehygh-hue/b2b-api-mcp-hub
sha256sum -c SHA256SUMS.txt
```

### 1. AI Coding Bugfix Sample (dataset)

```bash
curl -L -O https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/download/novel20-v1.0.0/ai_coding_bugfix_sample.jsonl
python3 -c "import json; rows=[json.loads(l) for l in open('ai_coding_bugfix_sample.jsonl', encoding='utf-8')]; print(len(rows), sum(r['verified'] for r in rows))"
# -> 50 50
```

Each record carries `buggy_code`, `fixed_code`, `test_code`, `task_description`, `error_type`, `root_cause`, `explanation`, `assert_count`, `verified`, `buggy_result`, `fixed_result`.

License: **CC-BY-4.0** — free to use with attribution ("AI Coding Bugfix Sample, 2026").

### 2. JSON Diff Lens — VS Code extension

```bash
code --install-extension json-diff-lens-0.1.0.vsix
```

Or: VS Code → Extensions → `…` → **Install from VSIX…** → pick `json-diff-lens-0.1.0.vsix`.

Commands: Copy Selection as Safe Redacted cURL · Mask Secrets in Selection · Redact & Format JSON · Compare Two .env Files (Secrets Masked) · Scan Document for Secrets. Requires VS Code 1.85+. No network calls.

### 3. Daily Metrics Note — Obsidian plugin

```bash
unzip obsidian-daily-metrics-note-1.0.0.zip -d "<your-vault>/.obsidian/plugins/"
# -> <your-vault>/.obsidian/plugins/daily-metrics-note/{manifest.json,main.js,styles.css,versions.json,README.md,LICENSE}
```

Then Obsidian → **Settings → Community plugins → Reload**, enable **Daily Metrics Note**. Minimum Obsidian 1.5.0. `examples/Daily/` (23 sample daily notes) lives in the source project; the dashboard renders KPI cards, a spending card with sparkline and a habit streak table from lines you already write in your daily note.

### 4. Discord Alert Bot — self-hosted

```bash
unzip discord-alert-bot-1.0.0.zip && cd discord-alert-bot
cp .env.example .env    # set DISCORD_TOKEN and DISCORD_CHANNEL_ID
docker compose up -d --build
docker compose logs -f
```

Node 22+ (uses `node:sqlite`), discord.js 14. Sources: `rss` · `github` · `webpage`. Offline dry run: `npm run dry-run` (no token, no network).

## Verify

- Dataset integrity: 50 records, 25 Python / 25 JavaScript, 50/50 `verified == true`, 182 assertions.
- `sha256sum -c SHA256SUMS.txt` for every attached file.
- VS Code extension `.vsix`: 11 entries (`extension/package.json`, `main` → `out/src/extension.js`, README, CHANGELOG, LICENSE, icon 128×128).
- Obsidian plugin zip: 6 files, CRC checked.
- Discord bot zip: 37 files, CRC checked (tests, fixtures, Dockerfile, docker-compose, systemd unit).

## Notes

- The VS Code extension is distributed here as a `.vsix` (install from file); no Marketplace publisher upload yet.
- The Obsidian plugin is a manual install (Community plugin directory submission pending).
- The Discord bot is self-hosted; you bring your own bot token. State stays in your local SQLite file.
- No tokens, API keys, personal data or payment info are included in any asset.
