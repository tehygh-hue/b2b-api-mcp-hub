#!/usr/bin/env python3
"""Build the static B2B API & MCP Hub site from source data.

Reads the canonical OpenAPI specs from ../rapidapi-* (when present) and writes
index.html, apis.json, llms.txt, llms-full.txt, sitemap.xml and robots.txt
into the hub root. No third-party dependencies (standard library only).
"""
from __future__ import annotations

import html
import json
import pathlib
import re
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
MONETIZATION = ROOT.parent

SITE = "https://tehygh-hue.github.io/b2b-api-mcp-hub/"
REPO = "https://github.com/tehygh-hue/b2b-api-mcp-hub"
ORG = "https://github.com/tehygh-hue"
WAITLIST_URL = REPO + "/issues/1"
APIFY_STORE = "https://apify.com/ecru_jaguar"
AGENSI_FREE = "https://www.agensi.io/skills/anti-slop-agent-skills-free-pack-2-skills"
UPDATED = "2026-12-26"
BUILD_STAMP = "2026-12-26T03:30:00+09:00"

API_MARKET_BASE = "https://api.market/store/workflowrefugee/"
MCP_BASE = "https://prod.api.market/api/mcp/workflowrefugee/"

PRICING = [
    {"plan": "Free trial", "price": "$0", "period": "", "quota": "50 calls / 7 days",
     "note": "Hard cap — no overage calls; all 5 endpoints"},
    {"plan": "Pro", "price": "$19", "period": "/mo", "quota": "1,000 requests / month",
     "note": "Hard cap — stops when quota is used"},
    {"plan": "Ultra", "price": "$49", "period": "/mo", "quota": "5,000 requests / month",
     "note": "Hard cap — stops when quota is used"},
]
# domain-trust-radar carries a 100-call free trial; every other API has 50.
FREE_TRIAL_CALLS = {"domain-trust-radar": 100}
# APIs approved and LIVE (purchasable) on API.market. Every other API is In Review.
API_MARKET_LIVE = {"ofac-sanctions-screening"}
OFAC_LIVE_URL = API_MARKET_BASE + "ofac-sanctions-screening"


def is_live(a: dict) -> bool:
    return a["slug"] in API_MARKET_LIVE


def pricing_for(a: dict) -> list[dict]:
    plans = [dict(p) for p in PRICING]
    calls = FREE_TRIAL_CALLS.get(a["slug"], 50)
    plans[0]["quota"] = f"{calls} calls / 7 days"
    return plans

# slug = API.market product slug; dir = local project folder; repo = GitHub repo name
APIS = [
    {
        "dir": "rapidapi-01-workflow-audit", "slug": "workflow-refugee-audit",
        "repo": "workflow-refugee-audit-api",
        "name": "Workflow Refugee Converter & Audit API",
        "short": "Audit Pipedream Workflows exports, score migration risk, and convert to n8n workflow JSON.",
        "tagline": "Audit Pipedream exports, score migration risk, convert to n8n JSON — MCP-ready",
        "group": "Developer Tools / Automation",
        "tags": ["pipedream", "n8n", "workflow-migration", "converter", "audit", "automation", "mcp", "ai-agent"],
        "curl": {"method": "POST", "path": "/v1/audit",
                 "body": {"workflow": {"name": "Inbound Lead Enricher",
                                       "triggers": [{"type": "http", "props": {"method": "POST", "path": "inbound-lead"}}],
                                       "steps": [{"namespace": "normalize_lead", "name": "Normalize Lead",
                                                  "lang": "nodejs20.x", "props": {},
                                                  "uses": {"registry": False,
                                                           "code": "export default defineComponent({ async run({ steps, $ }) { return { ok: true }; } });"}}],
                                       "deployments": {}}}},
    },
    {
        "dir": "rapidapi-02-compliance-risk", "slug": "us-compliance-recall-risk",
        "repo": "us-compliance-recall-risk-api",
        "name": "US Compliance & Recall Risk API",
        "short": "Screen products by brand, UPC or model against FDA + CPSC + NHTSA recalls with a 0–100 risk score.",
        "tagline": "Screen any product, brand, UPC or model against FDA + CPSC + NHTSA recalls — 0–100 risk score, action steps, MCP-ready",
        "group": "Business / Compliance & Risk",
        "tags": ["recall", "compliance", "fda", "openfda", "cpsc", "nhtsa", "product-safety", "ecommerce", "risk-score", "mcp"],
        "curl": {"method": "POST", "path": "/v1/risk-check",
                 "body": {"brand": "Vuly Play", "product": "Vuly Play Max 2.1 Swing Sets",
                          "category": "consumer_product", "lookback_days": 365}},
    },
    {
        "dir": "rapidapi-03-patch-priority", "slug": "dependency-patch-priority",
        "repo": "dependency-patch-priority-api",
        "name": "Dependency Patch Priority & Exploit Risk API",
        "short": "Score any package@version for patch urgency with OSV + CISA KEV + EPSS, fixed versions and a CI gate.",
        "tagline": "Score any package@version for patch urgency with OSV + CISA KEV + EPSS — 0–100 score, fixed version, CI gate boolean, MCP-ready",
        "group": "Developer Tools / Security",
        "tags": ["dependency", "vulnerability", "patch-priority", "osv", "cisa-kev", "epss", "exploit", "cvss", "sbom", "mcp"],
        "curl": {"method": "POST", "path": "/v1/package-risk",
                 "body": {"ecosystem": "Maven", "package": "org.apache.logging.log4j:log4j-core", "version": "2.14.1"}},
    },
    {
        "dir": "rapidapi-04-federal-register-diff", "slug": "federal-register-change-diff",
        "repo": "federal-register-change-diff-api",
        "name": "Federal Register Change-Diff Decision API",
        "short": "Typed diffs of U.S. federal rule changes — effective-date and comment-deadline moves, delays, corrections.",
        "tagline": "Detect effective-date & comment-deadline changes in U.S. federal rules — typed diffs, day deltas, 0–100 urgency score, MCP-ready",
        "group": "Government / Regulatory Data",
        "tags": ["federal-register", "regulation", "rulemaking", "compliance", "effective-date", "comment-deadline", "rin", "docket", "mcp"],
        "curl": {"method": "GET", "path": "/v1/changes?days=30&limit=10"},
    },
    {
        "dir": "rapidapi-05-usaspending-recompete", "slug": "usaspending-recompete-radar",
        "repo": "usaspending-recompete-radar-api",
        "name": "USAspending Federal Contract Recompete Radar API",
        "short": "Find US federal contracts expiring in 30–180 days — recompete_score 0–100, incumbent, agency, next action.",
        "tagline": "Find US federal contracts expiring in 30–180 days — recompete_score 0–100, incumbent, agency, next action, MCP-ready",
        "group": "Business / GovCon Intelligence",
        "tags": ["usaspending", "federal-contracts", "govcon", "recompete", "procurement", "incumbent", "naics", "bid-intelligence", "mcp"],
        "curl": {"method": "POST", "path": "/v1/recompetes", "body": {"limit": 10}},
    },
    {
        "dir": "rapidapi-06-sec-8k-signals", "slug": "sec-8k-signals",
        "repo": "sec-8k-signals-api",
        "name": "SEC EDGAR 8-K Material Event & Risk Signal API",
        "short": "Score U.S. public companies' SEC Form 8-K filings: item-based 0–100 severity score, alert level, event category.",
        "tagline": "Score any U.S. public company's Form 8-K filings (cyber incidents, executive changes, restatements) into an alert-ready 0–100 risk signal — MCP-ready",
        "group": "Finance / SEC Data",
        "tags": ["sec", "edgar", "8-k", "filings", "material-events", "risk-signals", "cyber-incident", "item-1.05", "item-5.02", "executive-changes", "mcp"],
        "curl": {"method": "POST", "path": "/v1/company-events",
                 "body": {"ticker": "AAPL", "days": 730, "limit": 10}},
    },
    {
        "dir": "rapidapi-07-clinical-trials-radar", "slug": "clinical-trials-radar",
        "repo": "clinical-trials-radar-api",
        "name": "ClinicalTrials.gov Sponsor Compliance & Delay Radar API",
        "short": "Find clinical trials with overdue results on ClinicalTrials.gov and score sponsor compliance risk (0–100).",
        "tagline": "Catch clinical trials with overdue results — FDAAA 801 signals, D-day/overdue days, 0–100 sponsor compliance risk, MCP-ready",
        "group": "Health / Clinical Trials Data",
        "tags": ["clinicaltrials.gov", "clinical-trials", "fdaaa-801", "results-reporting", "compliance", "pharma", "biotech", "sponsor", "overdue", "mcp"],
        "curl": {"method": "GET", "path": "/v1/overdue-results?limit=10"},
    },
    {
        "dir": "rapidapi-08-ofac-screening", "slug": "ofac-sanctions-screening",
        "repo": "ofac-sanctions-screening-api",
        "name": "US Sanctions & OFAC SDN Screening API",
        "short": "Fuzzy-screen names, crypto wallets, IMOs and vessels against the official OFAC SDN list: 0–100 score, decision.",
        "tagline": "Fuzzy-screen people, companies, vessels, aircraft and crypto wallets against the official U.S. Treasury OFAC SDN list — 0–100 match score, instant decision, MCP-ready",
        "group": "Finance / Compliance",
        "tags": ["ofac", "sdn", "sanctions", "sanctions-screening", "aml", "kyc", "compliance", "treasury", "fuzzy-matching", "crypto-address", "vessel", "mcp"],
        "curl": {"method": "POST", "path": "/v1/screen", "body": {"name": "Vladimir Putin"}},
    },
    {
        "dir": "rapidapi-09-supply-chain-hazards", "slug": "supply-chain-hazard",
        "repo": "supply-chain-hazard-api",
        "name": "US Supply-Chain Disruption & Hazard Alert API",
        "short": "Score any US facility's supply-chain disruption risk (0–100) from live NWS alerts and USGS earthquakes.",
        "tagline": "Live NWS weather alerts + USGS earthquakes → one 0–100 disruption risk score and a HALT/REROUTE/MONITOR/NORMAL action for any facility",
        "group": "Logistics & Supply Chain",
        "tags": ["supply-chain", "logistics", "risk-score", "weather-alerts", "nws", "noaa", "usgs", "earthquake", "warehouse", "data-center", "disruption", "mcp"],
        "curl": {"method": "GET", "path": "/v1/facility-risk?lat=37.7749&lon=-122.4194&radius_km=200&min_magnitude=2.5&name=SF%20DC-01"},
    },
    {
        "dir": "rapidapi-10-eol-radar", "slug": "stack-eol-radar",
        "repo": "stack-eol-risk-radar-api",
        "name": "Stack EOL & Deprecation Risk Radar API",
        "short": "Audit a tech stack for EOL risk: 0–100 score, typed status, upgrade target, CI/CD gate.",
        "tagline": "Audit any tech stack for EOL risk — 0–100 score, typed status, upgrade target, CI/CD gate, MCP-ready",
        "group": "Developer Tools / DevOps",
        "tags": ["end-of-life", "eol", "deprecation", "tech-stack-audit", "devops", "sre", "security", "compliance", "lifecycle", "upgrade", "kubernetes", "python", "nodejs", "mcp"],
        "curl": {"method": "GET", "path": "/v1/product-status?product=python&version=3.9.18"},
    },
    {
        "dir": "rapidapi-11-domain-trust-radar", "slug": "domain-trust-radar",
        "repo": "domain-trust-radar-api",
        "name": "Domain & Email Trust Posture Audit API",
        "short": "Domain trust audit: SPF/DMARC/MX/BIMI, CAA, DNSSEC, RDAP expiry, TLS certs — 0–100 score, issues, CI gate.",
        "tagline": "Audit any domain's email spoofing defenses, DNS security, registration and TLS in one call — 0–100 score, CI gate, MCP-ready",
        "group": "Security / Domain Intelligence",
        "tags": ["domain-audit", "email-security", "spf", "dmarc", "bimi", "mx", "dkim", "caa", "dnssec", "rdap", "certificate-transparency", "tls", "spoofing", "phishing", "mcp"],
        "curl": {"method": "GET", "path": "/v1/domain-audit?domain=github.com&as_of=2026-12-23"},
    },
    {
        "dir": "rapidapi-12-license-compliance-api", "slug": "oss-license-compliance",
        "repo": "oss-license-compliance-api",
        "name": "Open-Source License Compliance & Copyleft Risk Audit API",
        "short": "Audit open-source licenses: 0–100 copyleft risk score, category, commercial-safe verdict, obligations, CI gate, transitive scan.",
        "tagline": "Audit any open-source package for license risk — category, 0–100 score, commercial-safe verdict, obligations, CI gate, transitive scan",
        "group": "Developer Tools / Compliance",
        "tags": ["license-compliance", "open-source-license", "copyleft", "gpl", "agpl", "spdx", "license-audit", "sbom", "commercial-safe", "dependencies", "npm", "pypi", "maven", "cargo", "mcp"],
        "curl": {"method": "GET", "path": "/v1/license-check?ecosystem=npm&package=express&version=4.19.2"},
    },
]

APIFY_ACTORS = [
    {
        "id": "mastodon-fediverse-monitor", "actor": "ecru_jaguar/mastodon-fediverse-monitor",
        "name": "Mastodon Scraper — Hashtags, Accounts, Trends & Fediverse Monitor",
        "short": "Extract public Mastodon / Fediverse posts by hashtag, account, trending or instance timeline into one clean JSON schema.",
        "tags": ["mastodon", "fediverse", "social-listening", "scraper", "hashtag", "trends", "only-new"],
        "pricing": {"start": "$0.005 / run", "item": "$0.0009 / item", "per_1000": "$0.90 / 1,000 results"},
        "sample_input": {"hashtags": ["ai", "python"], "onlyNew": True},
    },
    {
        "id": "us-recall-monitor", "actor": "ecru_jaguar/us-recall-monitor",
        "name": "US Recall Monitor — FDA (openFDA) + CPSC + NHTSA Unified Recall Feed",
        "short": "One normalized recall feed from five official free government sources: FDA food/drug/device, CPSC, and NHTSA.",
        "tags": ["recall", "fda", "openfda", "cpsc", "nhtsa", "compliance", "monitoring", "only-new"],
        "pricing": {"start": "$0.002 / run", "item": "$0.0018 / recall", "per_1000": "$1.80 / 1,000 results"},
        "sample_input": {"sources": ["openfda_food", "cpsc", "nhtsa"], "onlyNew": True},
    },
    {
        "id": "apify-hacker-news-monitor", "actor": "ecru_jaguar/apify-hacker-news-monitor",
        "name": "Hacker News Monitor — Official HN API Feeds, Keyword Search & Comments",
        "short": "Monitor Hacker News with official key-free APIs: Firebase feeds + Algolia search, filters, top comments and only-new state.",
        "tags": ["hacker-news", "hn", "monitoring", "algolia", "keyword-search", "only-new"],
        "pricing": {"start": "$0.003 / run", "item": "$0.0008 / item", "per_1000": "$0.80 / 1,000 results"},
        "sample_input": {"sources": ["top", "search"], "searchQueries": ["AI agent"], "onlyNew": True},
    },
    {
        "id": "research-paper-monitor", "actor": "ecru_jaguar/research-paper-monitor",
        "name": "Research Paper Monitor — arXiv + PubMed Unified Search & Only-New Alerts",
        "short": "arXiv + PubMed in one run, 24-field normalized schema, cross-source de-duplication and incremental only-new alerts.",
        "tags": ["arxiv", "pubmed", "research", "papers", "monitoring", "deduplication", "only-new"],
        "pricing": {"start": "$0.003 / run", "item": "$0.001 / paper", "per_1000": "$1.00 / 1,000 results"},
        "sample_input": {"searchQueries": ["large language model"], "sources": ["arxiv", "pubmed"], "lookbackHours": 168, "onlyNew": True},
    },
    {
        "id": "federal-register-change-monitor", "actor": "ecru_jaguar/federal-register-change-monitor",
        "name": "Federal Register Change Monitor — Effective-Date Diffs, Comment Deadlines & Delay/Correction Alerts",
        "short": "Diff Federal Register rulemakings over time: effective-date moves, comment deadlines, delays, corrections and withdrawals.",
        "tags": ["federal-register", "regulation", "change-detection", "effective-date", "comment-deadline", "monitoring", "only-new"],
        "pricing": {"start": "$0.003 / run", "item": "$0.0015 / document", "per_1000": "$1.50 / 1,000 results"},
        "sample_input": {"trackChanges": True, "significantOnly": True, "lookbackHours": 168},
    },
]

MCP_SERVERS = [
    {
        "id": "pipedream-n8n-mcp", "package": "@tehygh/pipedream-n8n-mcp",
        "name": "Pipedream → n8n Migration MCP",
        "short": "MCP server that exposes Pipedream→n8n audit, convert, diff and migration facts as AI-agent tools against the live Workflow Refugee API.",
        "upstream": "https://workflow-refugee-audit-api.onrender.com",
        "tools": ["audit_pipedream_workflow", "convert_pipedream_to_n8n", "diff_pipedream_to_n8n",
                  "check_workflow_audit_api_health", "pipedream_migration_facts"],
        "status": "GitHub repo public (smoke 24/24, unit 19/19) · release v1.0.1 published 2026-12-24 (Glama auto-release; Glama page still shows v1.0.0 until its next build) · Glama listing claimed: TDQS 4.1/5 (A), Discovery 83% · npm publish pending — install from GitHub now: `npx -y github:tehygh-hue/pipedream-n8n-mcp` (npm `@tehygh/pipedream-n8n-mcp` returns 404 until published).",
        "github": "https://github.com/tehygh-hue/pipedream-n8n-mcp",
        "release": "https://github.com/tehygh-hue/pipedream-n8n-mcp/releases/tag/v1.0.1",
        "glama": "https://glama.ai/mcp/servers/tehygh-hue/pipedream-n8n-mcp",
        "glamaNote": "TDQS 4.1/5 (A) · Discovery 83%",
        "latestVersion": "1.0.1",
        "install": "npx -y github:tehygh-hue/pipedream-n8n-mcp",
    },
    {
        "id": "regulatory-recall-mcp", "package": "@tehygh/regulatory-recall-mcp",
        "name": "US Regulatory & Recall Monitor MCP",
        "short": "MCP server for Federal Register search/change tracking and US recall search (FDA openFDA + CPSC + NHTSA) on keyless official APIs.",
        "upstream": "FDA openFDA · CPSC · NHTSA · FederalRegister.gov (keyless official APIs)",
        "tools": ["search_federal_register_documents", "get_federal_register_document",
                  "track_federal_register_changes", "search_us_recalls", "get_premium_monitors"],
        "status": "GitHub repo public (smoke 24/24, unit 19/19) · release v1.0.1 published 2026-12-24 (Glama auto-release; Glama page still shows v1.0.0 until its next build) · Glama listing claimed: TDQS 4.1/5 (A), Discovery 83% · npm publish pending — install from GitHub now: `npx -y github:tehygh-hue/regulatory-recall-mcp` (npm `@tehygh/regulatory-recall-mcp` returns 404 until published).",
        "github": "https://github.com/tehygh-hue/regulatory-recall-mcp",
        "release": "https://github.com/tehygh-hue/regulatory-recall-mcp/releases/tag/v1.0.1",
        "glama": "https://glama.ai/mcp/servers/tehygh-hue/regulatory-recall-mcp",
        "glamaNote": "TDQS 4.1/5 (A) · Discovery 83%",
        "latestVersion": "1.0.1",
        "install": "npx -y github:tehygh-hue/regulatory-recall-mcp",
    },
]

AUTOMATION = [
    {
        "id": "pipedream-to-n8n",
        "name": "Pipedream → n8n Migration Kit (free browser tool + batch converter)",
        "short": "Free, 100% in-browser analyzer/converter for Pipedream Workflows exports (project_export ZIP, GitHub Sync ZIP, workflow JSON) → n8n workflow JSON. No upload, no cookies, works offline.",
        "site": "https://tehygh-hue.github.io/pipedream-to-n8n/",
        "github": "https://github.com/tehygh-hue/pipedream-to-n8n",
        "packs": [
            {"name": "1–10 workflows", "price": "$9"},
            {"name": "11–50 workflows", "price": "$19"},
            {"name": "Unlimited", "price": "$29"},
        ],
        "waitlist": WAITLIST_URL,
        "note": "The in-browser analyzer/converter is free (1 workflow). Batch conversion runs through the REST API or the paid pack ($9 / $19 / $29) — checkout is opening soon; join the waitlist issue to be notified.",
        "tags": ["pipedream", "n8n", "migration", "converter", "browser-tool", "offline"],
    },
    {
        "id": "n8n-change-alert-pack",
        "name": "Compliance & Change-Alert — n8n Workflow Pack (free starter + Pro 12 workflows)",
        "short": "2 free n8n workflows (Federal Register daily digest, US recall alerts) plus 10 Pro workflows wired to live Apify Actors and REST APIs for Slack / email / webhook alerts.",
        "github": "https://github.com/tehygh-hue/n8n-change-alert-pack",
        "site": None,
        "packs": [
            {"name": "Free starter (2 workflows)", "price": "$0"},
            {"name": "Pro pack (12 workflows)", "price": "$19"},
            {"name": "Agency License", "price": "$49"},
        ],
        "waitlist": WAITLIST_URL,
        "note": "Free 2-workflow starter stays on GitHub. Paid packs (Pro 12 workflows $19, Agency License $49) are waiting for checkout to open — join the waitlist issue.",
        "tags": ["n8n", "workflow", "compliance", "federal-register", "recall", "slack", "automation"],
    },
]

RELEASE_TAG = "novel20-v1.0.0"
RELEASE_URL = f"{REPO}/releases/tag/{RELEASE_TAG}"
RELEASE_DL = f"{REPO}/releases/download/{RELEASE_TAG}"

# Free, non-overlapping releases published 2026-12-24 (GitHub Release novel20-v1.0.0)
RELEASES = [
    {
        "id": "ai-coding-bugfix-sample",
        "name": "AI Coding Bugfix Sample — 50 Verified Bug → Fix Pairs (Python + JavaScript)",
        "short": "50 realistic programming bugs paired with the corrected implementation, executable tests, root cause and explanation — 25 Python + 25 JavaScript, 182 executable assertions, 50/50 verified (buggy FAIL → fixed PASS).",
        "kind": "Dataset · CC-BY-4.0",
        "links": [
            {"label": "Download JSONL (50 records)", "url": f"{RELEASE_DL}/ai_coding_bugfix_sample.jsonl", "primary": True},
            {"label": "Validation report", "url": f"{RELEASE_DL}/validation_report.md"},
            {"label": "Release novel20-v1.0.0", "url": RELEASE_URL},
        ],
        "cmd": f"curl -L -O {RELEASE_DL}/ai_coding_bugfix_sample.jsonl",
        "note": "50 records · 25 Python / 25 JS · 182 assertions · 49 categories · CC-BY-4.0 (attribution: \"AI Coding Bugfix Sample, 2026\"). Validation report ships with the release.",
        "tags": ["dataset", "python", "javascript", "bug-fix", "jsonl", "verified-tests", "cc-by-4.0", "benchmark"],
    },
    {
        "id": "json-diff-lens",
        "name": "JSON Diff Lens — VS Code extension (safe redacted cURL, JSON & .env masking)",
        "short": "One-command redaction toolkit for VS Code: turn \"Copy as cURL\" into a masked cURL, redact JSON / YAML / .env secrets, diff two .env files without revealing values, and scan a document for secret-like material. 100% local.",
        "kind": "VS Code extension · 0.1.0 · MIT",
        "links": [
            {"label": "Download json-diff-lens-0.1.0.vsix", "url": f"{RELEASE_DL}/json-diff-lens-0.1.0.vsix", "primary": True},
            {"label": "Release novel20-v1.0.0", "url": RELEASE_URL},
        ],
        "cmd": "code --install-extension json-diff-lens-0.1.0.vsix",
        "note": "5 commands · 3 settings · 2 keybindings · 48 unit tests · VS Code 1.85+ · zero network calls and no telemetry.",
        "tags": ["vscode", "extension", "redact", "curl", "json", "env", "secrets", "privacy"],
    },
    {
        "id": "daily-metrics-note",
        "name": "Daily Metrics Note — Obsidian plugin (local-only KPI / spending / habit dashboard)",
        "short": "Turns the numbers you already write in your daily note (frontmatter or inline bullets) into a styled dashboard note: KPI cards, a spending card with sparkline, and a habit streak table across 7 / 30 / 90-day windows.",
        "kind": "Obsidian plugin · 1.0.0 · MIT",
        "links": [
            {"label": "Download obsidian-daily-metrics-note-1.0.0.zip", "url": f"{RELEASE_DL}/obsidian-daily-metrics-note-1.0.0.zip", "primary": True},
            {"label": "Release novel20-v1.0.0", "url": RELEASE_URL},
        ],
        "cmd": "unzip obsidian-daily-metrics-note-1.0.0.zip -d \"<vault>/.obsidian/plugins/\"\n# Obsidian → Settings → Community plugins → Reload → enable Daily Metrics Note",
        "note": "22 unit tests · minAppVersion 1.5.0 · zero network · zip contains manifest.json, main.js, styles.css, versions.json, README, LICENSE.",
        "tags": ["obsidian", "plugin", "dashboard", "kpi", "habits", "spending", "daily-notes", "markdown"],
    },
    {
        "id": "discord-alert-bot",
        "name": "Discord Alert Bot — RSS + GitHub Releases + Web-Page Change alerts (3-line summaries)",
        "short": "Self-hosted Discord bot for crypto / airdrop / research communities: watches RSS/Atom feeds, GitHub Releases and any HTML/JSON page, and posts a 3-line alert per new item with SQLite dedupe, keyword filters and per-source channels.",
        "kind": "Self-hosted bot · 1.0.0 · MIT",
        "links": [
            {"label": "Download discord-alert-bot-1.0.0.zip", "url": f"{RELEASE_DL}/discord-alert-bot-1.0.0.zip", "primary": True},
            {"label": "Release novel20-v1.0.0", "url": RELEASE_URL},
        ],
        "cmd": "unzip discord-alert-bot-1.0.0.zip && cd discord-alert-bot && cp .env.example .env\ndocker compose up -d --build",
        "note": "Node 22+ · discord.js 14 · node:sqlite · Dockerfile + docker-compose + systemd unit · 55 tests · offline dry-run (npm run dry-run).",
        "tags": ["discord", "bot", "rss", "github-releases", "monitoring", "alerts", "docker", "sqlite", "automation"],
    },
    {
        "id": "anti-slop-agent-skills",
        "name": "Anti-Slop Agent Skills — Free Pack (2 Claude Code / Cursor / Codex skills)",
        "short": "Two MIT Agent Skills (SKILL.md) that strip AI slop from landing pages (saas-landing-anti-slop) and Show HN posts (show-hn-draft), each with a tested before → after. Live on Agensi, RuleSell and AIMarket24.",
        "kind": "Agent Skills · Free Pack · MIT",
        "links": [
            {"label": "Agensi listing · LIVE", "url": "https://www.agensi.io/skills/anti-slop-agent-skills-free-pack-2-skills", "primary": True},
            {"label": "RuleSell listing · LIVE", "url": "https://www.rulesell.com/r/anti-slop-agent-skills-landing-page-show-hn-free-pack"},
            {"label": "AIMarket24 listing · LIVE ($1)", "url": "https://aimarket24.pro/listing/anti-slop-agent-skills-free-pack-2-skills-for-claude-code-cu-25d859"},
            {"label": "GitHub repo", "url": "https://github.com/tehygh-hue/anti-slop-agent-skills"},
            {"label": "Preview store", "url": "https://tehygh-hue.github.io/anti-slop-agent-skills/"},
            {"label": "Write-up (Hashnode)", "url": "https://shipitreviewed.hashnode.dev/two-mcp-servers-and-two-claude-skills-what-passed-glama-and-marketplace-review-and-what-got-rejected"},
        ],
        "cmd": "curl -fsSL https://raw.githubusercontent.com/tehygh-hue/anti-slop-agent-skills/main/install.sh | bash -s all",
        "note": "Marketplace status 2026-12-24: Agensi · LIVE (1 live, 0 pending) · RuleSell · LIVE (Free Pack) · AIMarket24 · LIVE at $1 (site minimum; payout not connected) · AIMX · in review (free v1.1.0).",
        "tags": ["agent-skills", "claude-code", "cursor", "codex", "landing-page", "show-hn", "anti-slop", "skill.md"],
    },
]


def load_openapi_endpoints(dirname: str):
    p = MONETIZATION / dirname / "docs" / "openapi.json"
    if not p.exists():
        return []
    spec = json.loads(p.read_text(encoding="utf-8"))
    out = []
    for path, ops in spec.get("paths", {}).items():
        for method, op in ops.items():
            out.append({
                "method": method.upper(),
                "path": path,
                "operationId": op.get("operationId", ""),
                "summary": op.get("summary", ""),
            })
    return out


def base_url(a: dict) -> str:
    # Render URL is the service host; it is also recorded in the listing file.
    host = a["repo"].replace("-api", "-api")
    return f"https://{host}.onrender.com"


def build_curl(a: dict) -> str:
    base = base_url(a)
    c = a["curl"]
    url = base + c["path"]
    if c["method"] == "GET":
        return f'curl -s "{url}" \\\n  -H "Authorization: Bearer $API_MARKET_KEY"'
    body = json.dumps(c["body"], ensure_ascii=False)
    return (f'curl -X {c["method"]} "{url}" \\\n'
            f'  -H "Content-Type: application/json" \\\n'
            f'  -H "Authorization: Bearer $API_MARKET_KEY" \\\n'
            f"  -d '{body}'")


def build_actor_curl(ac: dict) -> str:
    return (f'curl -X POST "https://api.apify.com/v2/acts/{ac["actor"].replace("/", "~")}'
            f'/run-sync-get-dataset-items?token=$APIFY_TOKEN" \\\n'
            f'  -H "Content-Type: application/json" \\\n'
            f"  -d '{json.dumps(ac['sample_input'], ensure_ascii=False)}'")


def api_record(a: dict) -> dict:
    base = base_url(a)
    return {
        "type": "api",
        "id": a["slug"],
        "name": a["name"],
        "slug": a["slug"],
        "description": a["short"],
        "tagline": a["tagline"],
        "category": a["group"],
        "tags": a["tags"],
        "baseURL": base,
        "docsURL": base + "/docs",
        "openapiURL": base + "/openapi.json",
        "healthURL": base + "/health",
        "apiMarketURL": API_MARKET_BASE + a["slug"],
        "mcpURL": MCP_BASE + a["slug"],
        "githubURL": f"https://github.com/tehygh-hue/{a['repo']}",
        "status": (
            {
                "render": "live",
                "apiMarketLive": True,
                "apiMarket": "LIVE on API.market — subscribe now (Free $0 · 50 calls HARD · Pro $19/mo · Ultra $49/mo · PAYG $0.0228/call)",
                "mcp": "LIVE — Streamable HTTP; tool calls need the API.market key header x-api-market-key",
            }
            if is_live(a)
            else {
                "render": "live",
                "apiMarketLive": False,
                "apiMarket": "In Review (not yet purchasable; preview returns 404 via curl until approved)",
                "mcp": "Auto-generated; activates after API.market approval (HTTP 404 -32001 before)",
            }
        ),
        "endpoints": load_openapi_endpoints(a["dir"]),
        "pricing": pricing_for(a),
        "curl": build_curl(a),
        "searchText": " ".join([a["name"], a["short"], a["tagline"], a["group"], " ".join(a["tags"]),
                                a["slug"], a["repo"]]).lower(),
    }


def actor_record(ac: dict) -> dict:
    return {
        "type": "actor",
        "id": ac["id"],
        "name": ac["name"],
        "slug": ac["actor"],
        "description": ac["short"],
        "tags": ac["tags"],
        "storeURL": f"https://apify.com/{ac['actor']}",
        "githubURL": f"https://github.com/tehygh-hue/{ac['id']}",
        "pricing": ac["pricing"],
        "curl": build_actor_curl(ac),
        "sampleInput": ac["sample_input"],
        "searchText": " ".join([ac["name"], ac["short"], " ".join(ac["tags"]), ac["actor"]]).lower(),
    }


def mcp_record(m: dict) -> dict:
    install = m.get("install") or f"npx -y {m['package']}"
    return {
        "type": "mcp",
        "id": m["id"],
        "name": m["name"],
        "package": m["package"],
        "description": m["short"],
        "tools": m["tools"],
        "upstream": m["upstream"],
        "install": install,
        "npmInstall": f"npx -y {m['package']}",
        "httpMode": f"MCP_TRANSPORT=http PORT=3000 {install}",
        "status": m["status"],
        "githubURL": m["github"],
        "glamaURL": m.get("glama"),
        "releaseURL": m.get("release"),
        "glamaNote": m.get("glamaNote", ""),
        "latestVersion": m.get("latestVersion", ""),
        "searchText": " ".join([m["name"], m["short"], m["package"], " ".join(m["tools"]), "mcp server"]).lower(),
    }


def automation_record(t: dict) -> dict:
    return {
        "type": "automation",
        "id": t["id"],
        "name": t["name"],
        "description": t["short"],
        "siteURL": t["site"],
        "githubURL": t["github"],
        "packs": t.get("packs", []),
        "waitlist": t.get("waitlist"),
        "note": t.get("note", ""),
        "tags": t["tags"],
        "searchText": " ".join([t["name"], t["short"], " ".join(t["tags"])]).lower(),
    }


def release_record(r: dict) -> dict:
    return {
        "type": "release",
        "id": r["id"],
        "name": r["name"],
        "description": r["short"],
        "kind": r["kind"],
        "links": r["links"],
        "cmd": r.get("cmd", ""),
        "note": r.get("note", ""),
        "tags": r["tags"],
        "searchText": " ".join([r["name"], r["short"], r["kind"], " ".join(r["tags"])]).lower(),
    }


def build_jsonld(api_recs, actor_recs, mcp_recs, auto_recs, release_recs=()) -> str:
    graph = [{
        "@type": "DataCatalog",
        "@id": SITE + "#catalog",
        "name": "B2B API & MCP Hub",
        "description": "Searchable catalog of production B2B APIs, Apify Actors, MCP servers and automation packs for developers and AI agents.",
        "url": SITE,
        "dateModified": UPDATED,
        "inLanguage": "en",
        "publisher": {"@type": "Organization", "name": "tehygh-hue", "url": ORG},
        "hasPart": [{"@id": SITE + "#" + r["id"]} for r in api_recs + actor_recs + mcp_recs + auto_recs + release_recs],
    }]
    for r in api_recs:
        graph.append({
            "@type": "SoftwareApplication",
            "@id": SITE + "#" + r["id"],
            "name": r["name"],
            "description": r["description"],
            "applicationCategory": "DeveloperApplication",
            "applicationSubCategory": r["category"],
            "operatingSystem": "Web API (REST / OpenAPI 3.1 / MCP)",
            "url": r["docsURL"],
            "sameAs": [r["githubURL"], r["apiMarketURL"]],
            "keywords": ", ".join(r["tags"]),
            "availability": "https://schema.org/InStock" if r["status"].get("apiMarketLive") else "https://schema.org/PreOrder",
            "offers": [
                {"@type": "Offer", "name": p["plan"], "price": p["price"].replace("$", ""),
                 "priceCurrency": "USD", "description": f'{p["quota"]} — {p["note"]}'}
                for p in r["pricing"]
            ],
            "provider": {"@type": "Organization", "name": "tehygh-hue", "url": ORG},
        })
    for r in actor_recs:
        graph.append({
            "@type": "SoftwareApplication",
            "@id": SITE + "#" + r["id"],
            "name": r["name"],
            "description": r["description"],
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Apify Cloud Actor",
            "url": r["storeURL"],
            "sameAs": [r["githubURL"]],
            "offers": {"@type": "Offer", "price": r["pricing"]["per_1000"].split(" ")[0].replace("$", ""),
                       "priceCurrency": "USD",
                       "description": f'Pay-per-event: {r["pricing"]["start"]} + {r["pricing"]["item"]}'},
            "provider": {"@type": "Organization", "name": "tehygh-hue", "url": ORG},
        })
    for r in mcp_recs:
        graph.append({
            "@type": "SoftwareApplication",
            "@id": SITE + "#" + r["id"],
            "name": r["name"],
            "description": r["description"],
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "MCP (stdio / Streamable HTTP)",
            "url": SITE + "#" + r["id"],
            "keywords": ", ".join(r["tools"]),
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "description": "Free open-source MCP server"},
        })
    for r in auto_recs:
        graph.append({
            "@type": "SoftwareApplication",
            "@id": SITE + "#" + r["id"],
            "name": r["name"],
            "description": r["description"],
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Web / n8n",
            "url": r["siteURL"] or r["githubURL"],
        })
    for r in release_recs:
        graph.append({
            "@type": "SoftwareApplication",
            "@id": SITE + "#" + r["id"],
            "name": r["name"],
            "description": r["description"],
            "applicationCategory": "DeveloperApplication",
            "applicationSubCategory": r["kind"],
            "operatingSystem": "Cross-platform (local)",
            "url": r["links"][0]["url"],
            "sameAs": [l["url"] for l in r["links"][1:]],
            "keywords": ", ".join(r["tags"]),
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "description": "Free open-source release"},
            "provider": {"@type": "Organization", "name": "tehygh-hue", "url": ORG},
        })
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>B2B API &amp; MCP Hub — 12 B2B APIs, 5 Apify Actors, 2 MCP Servers, Automation Packs, Free Releases</title>
<meta name="description" content="Searchable developer catalog of production B2B APIs (OpenAPI 3.1 + MCP-ready), Apify Actors, MCP servers, automation packs and free open-source releases (dataset, VS Code extension, Obsidian plugin, Discord bot, Agent Skills). Swagger docs, pricing, sample curl and download links for every item.">
<link rel="canonical" href="__SITE__">
<meta property="og:title" content="B2B API &amp; MCP Hub">
<meta property="og:description" content="12 OpenAPI/MCP-ready B2B APIs, 5 Apify Actors, 2 MCP servers, automation packs and 5 free releases / Agent Skills — searchable catalog for developers and AI agents.">
<meta property="og:type" content="website">
<meta property="og:url" content="__SITE__">
<style>
:root{
  --bg:#0b0f17; --panel:#121826; --panel-2:#182133; --border:#25314a; --text:#e6edf7; --muted:#93a4bd;
  --accent:#5b9dff; --accent-ink:#04122b; --green:#3ddc97; --amber:#ffb454; --red:#ff6b6b; --chip:#1c2740;
  --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,"Noto Sans",sans-serif;
}
html[data-theme="light"]{
  --bg:#f4f7fb; --panel:#ffffff; --panel-2:#f0f4fa; --border:#d7e0ee; --text:#111a2b; --muted:#5a6b85;
  --accent:#1f5fd6; --accent-ink:#ffffff; --green:#0f8a5f; --amber:#a56300; --red:#c53030; --chip:#eaeff8;
}
@media (prefers-color-scheme: light){
  html:not([data-theme]){ --bg:#f4f7fb; --panel:#ffffff; --panel-2:#f0f4fa; --border:#d7e0ee; --text:#111a2b; --muted:#5a6b85; --accent:#1f5fd6; --accent-ink:#ffffff; --green:#0f8a5f; --amber:#a56300; --red:#c53030; --chip:#eaeff8; }
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--text);font-family:var(--sans);line-height:1.55}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
header.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--border)}
.top-row{display:flex;align-items:center;gap:14px;padding:12px 0;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:18px;letter-spacing:-.2px;white-space:nowrap}
.brand .dot{width:11px;height:11px;border-radius:50%;background:linear-gradient(135deg,var(--accent),var(--green));display:inline-block}
.nav{display:flex;gap:14px;align-items:center;margin-left:auto;flex-wrap:wrap;font-size:13.5px}
.nav a{color:var(--muted)}
.nav a:hover{color:var(--accent)}
.theme-btn{background:var(--panel-2);color:var(--text);border:1px solid var(--border);border-radius:999px;padding:6px 12px;font-size:12.5px;cursor:pointer}
.theme-btn:hover{border-color:var(--accent)}
.hero{padding:34px 0 18px}
.hero h1{font-size:clamp(26px,4vw,40px);line-height:1.15;margin:0 0 10px;letter-spacing:-.8px}
.hero p.lead{margin:0 0 18px;color:var(--muted);font-size:16.5px;max-width:860px}
.cta-band{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin:4px 0 6px}
.cta-col{background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:14px 16px}
.cta-col h2{font-size:15px;margin:0 0 4px}
.cta-col p{font-size:13px;color:var(--muted);margin:0 0 8px}
.cta-col .actions{margin:8px 0 0}
.live-now{display:flex;gap:14px;flex-wrap:wrap;align-items:center;justify-content:space-between;background:linear-gradient(135deg,color-mix(in srgb,var(--green) 16%,var(--panel)),var(--panel));border:1px solid color-mix(in srgb,var(--green) 55%,var(--border));border-radius:14px;padding:14px 18px;margin:8px 0 12px}
.live-now h2{margin:6px 0 4px;font-size:17px;line-height:1.3}
.live-now p{margin:0;color:var(--muted);font-size:13.5px;max-width:760px}
.live-now .actions{margin:0}
.cta-line{margin-top:12px;font-size:13px;color:var(--muted);border-top:1px dashed var(--border);padding-top:10px}
.cta-line a{color:var(--accent)}
.stats{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 6px}
.stat{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:8px 14px;font-size:13px;color:var(--muted)}
.stat b{color:var(--text);font-size:15px;margin-right:4px}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:18px 0 8px}
.search{flex:1 1 300px;min-width:240px;display:flex;align-items:center;gap:8px;background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:9px 12px}
.search:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 22%,transparent)}
.search input{all:unset;flex:1;color:var(--text);font-size:15px}
.search input::placeholder{color:var(--muted)}
.filters{display:flex;gap:8px;flex-wrap:wrap}
.filter{background:var(--panel);color:var(--muted);border:1px solid var(--border);border-radius:999px;padding:8px 13px;font-size:13px;cursor:pointer}
.filter:hover{color:var(--text);border-color:var(--accent)}
.filter[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent);font-weight:650}
.count-line{color:var(--muted);font-size:13px;margin:6px 0 14px}
.cards{display:flex;flex-direction:column;gap:18px;padding-bottom:40px}
.card{background:var(--panel);border:1px solid var(--border);border-radius:16px;padding:20px 22px;scroll-margin-top:90px}
.card.hidden{display:none}
.card-head{display:flex;gap:10px;align-items:flex-start;flex-wrap:wrap;justify-content:space-between}
.card h2{font-size:20px;line-height:1.25;margin:0;letter-spacing:-.3px}
.badges{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.badge{font-size:11.5px;font-weight:650;border-radius:999px;padding:3px 9px;border:1px solid var(--border);color:var(--muted);background:var(--panel-2);white-space:nowrap}
.badge.type-api{color:var(--accent);border-color:color-mix(in srgb,var(--accent) 45%,var(--border))}
.badge.type-actor{color:var(--amber);border-color:color-mix(in srgb,var(--amber) 45%,var(--border))}
.badge.type-mcp{color:var(--green);border-color:color-mix(in srgb,var(--green) 45%,var(--border))}
.badge.type-automation{color:var(--text)}
.badge.type-release{color:#c792ea;border-color:color-mix(in srgb,#c792ea 45%,var(--border))}
.badge.live{color:var(--green);border-color:color-mix(in srgb,var(--green) 45%,var(--border))}
.badge.pending{color:var(--amber);border-color:color-mix(in srgb,var(--amber) 45%,var(--border))}
.tagline{margin:8px 0 6px;font-size:15px;color:var(--text)}
.desc{margin:0 0 10px;color:var(--muted);font-size:14px}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 12px}
.tag{font-size:11.5px;background:var(--chip);color:var(--muted);border-radius:6px;padding:2px 7px;font-family:var(--mono)}
.section-label{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:14px 0 6px;font-weight:700}
table.ep{width:100%;border-collapse:collapse;font-size:13px}
table.ep td{padding:5px 8px;border-top:1px solid var(--border);vertical-align:top}
table.ep tr:first-child td{border-top:none}
table.ep td.method{width:64px;white-space:nowrap}
.m{font-family:var(--mono);font-size:11.5px;font-weight:700;padding:1px 6px;border-radius:5px;background:var(--chip);color:var(--text)}
.m.GET{color:var(--green)} .m.POST{color:var(--accent)}
table.ep code{font-family:var(--mono);font-size:12.5px;color:var(--text);word-break:break-word}
table.ep .op{font-family:var(--mono);font-size:11.5px;color:var(--muted)}
table.ep .sum{color:var(--muted)}
.plans{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin-top:6px}
.plan{background:var(--panel-2);border:1px solid var(--border);border-radius:12px;padding:10px 12px}
.plan .pname{font-size:12px;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.05em}
.plan .pprice{font-size:20px;font-weight:750;margin:2px 0}
.plan .pprice span{font-size:12px;color:var(--muted);font-weight:500}
.plan .pq{font-size:12.5px;color:var(--text)}
.plan .pn{font-size:11.5px;color:var(--muted);margin-top:2px}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 4px;align-items:center}
.btn{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;border-radius:9px;padding:7px 12px;border:1px solid var(--border);background:var(--panel-2);color:var(--text);cursor:pointer;text-decoration:none}
.btn:hover{border-color:var(--accent);text-decoration:none}
.btn.primary{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.btn.primary:hover{filter:brightness(1.08)}
.btn.ghost{background:transparent;color:var(--muted)}
.btn.ghost:hover{color:var(--text)}
.btn.copied{border-color:var(--green);color:var(--green)}
details.curl{margin-top:10px;border:1px solid var(--border);border-radius:10px;background:var(--panel-2);overflow:hidden}
details.curl summary{cursor:pointer;padding:8px 12px;font-size:13px;color:var(--muted);font-weight:600;user-select:none}
details.curl[open] summary{border-bottom:1px solid var(--border)}
.code-wrap{position:relative}
pre.code{margin:0;padding:12px 14px;overflow-x:auto;font-family:var(--mono);font-size:12.5px;line-height:1.5;color:var(--text);white-space:pre}
.code-copy{position:absolute;top:8px;right:8px;font-size:11.5px;padding:4px 9px}
.tools{margin:6px 0 0;padding-left:18px;font-size:13.5px;color:var(--muted)}
.tools code{font-family:var(--mono);color:var(--text);font-size:12.5px}
.note{font-size:12.5px;color:var(--amber);background:color-mix(in srgb,var(--amber) 10%,transparent);border:1px solid color-mix(in srgb,var(--amber) 35%,var(--border));border-radius:9px;padding:8px 11px;margin-top:10px}
.tier-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.tier{display:inline-flex;gap:6px;align-items:center;border:1px solid var(--border);border-radius:10px;padding:8px 12px;background:var(--panel-2);font-size:13px;color:var(--text)}
.tier b{font-size:15px}
.tier a{color:var(--accent)}
footer{border-top:1px solid var(--border);padding:22px 0 40px;color:var(--muted);font-size:12.5px}
footer p{margin:6px 0}
.kv{font-family:var(--mono);font-size:12px;color:var(--muted)}
.empty{padding:40px 0;text-align:center;color:var(--muted)}
@media (max-width:640px){
  .card{padding:16px}
  .card h2{font-size:18px}
  .nav{gap:10px}
}
</style>
<script type="application/ld+json">
__JSONLD__
</script>
</head>
<body>
<header class="top">
  <div class="wrap top-row">
    <div class="brand"><span class="dot" aria-hidden="true"></span>B2B API &amp; MCP Hub</div>
    <nav class="nav" aria-label="Machine-readable files">
      <a href="free-packs/">Free Packs</a>
      <a href="llms.txt">llms.txt</a>
      <a href="llms-full.txt">llms-full.txt</a>
      <a href="apis.json">apis.json</a>
      <a href="sitemap.xml">sitemap.xml</a>
      <a href="__REPO__" rel="noopener">GitHub</a>
      <button class="theme-btn" id="themeBtn" type="button" aria-label="Toggle color theme">☀︎ / ☾</button>
    </nav>
  </div>
</header>

<main class="wrap">
  <section class="hero">
    <h1>B2B API &amp; MCP Hub</h1>
    <p class="lead">A single, searchable catalog of our production <strong>B2B APIs</strong>, <strong>Apify Actors</strong>, <strong>MCP servers</strong>, <strong>automation packs</strong> and <strong>free open-source releases</strong> — with Swagger docs, OpenAPI specs, MCP endpoints, pricing, download links and copy-ready sample <code>curl</code> for developers and AI agents.</p>
    <div class="stats" id="stats"></div>
  </section>

  <section class="live-now" id="live-now" aria-label="LIVE NOW on API.market">
    <div>
      <span class="badge live">● LIVE NOW on API.market</span>
      <h2>US Sanctions &amp; OFAC SDN Screening API — approved &amp; purchasable now</h2>
      <p>Fuzzy-screen people, companies, vessels, aircraft and crypto wallets against the official U.S. Treasury OFAC SDN list — 0–100 match score, instant BLOCK / MANUAL_REVIEW / CLEAR decision, MCP endpoint live. <strong>Free $0 (50 calls HARD) · Pro $19/mo · Ultra $49/mo · PAYG $0.0228/call.</strong> The other 11 APIs are still in review.</p>
    </div>
    <div class="actions">
      <a class="btn primary" href="https://api.market/store/workflowrefugee/ofac-sanctions-screening" rel="noopener" target="_blank">Subscribe on API.market · LIVE →</a>
      <a class="btn" href="#ofac-sanctions-screening">Details</a>
    </div>
  </section>

  <section class="cta-band" aria-label="Start free, upgrade when ready">
    <div class="cta-col">
      <h2>1 · Start free</h2>
      <p>Install an MCP server from GitHub, run the free Anti-Slop Agent Skills pack on Agensi, or download a verified release from novel20-v1.0.0.</p>
      <div class="actions">
        <a class="btn primary" href="free-packs/">5 Free Creator Packs · direct download</a>
        <a class="btn primary" href="https://www.agensi.io/skills/anti-slop-agent-skills-free-pack-2-skills" rel="noopener" target="_blank">Free Agent Skills · Agensi LIVE</a>
        <a class="btn" href="https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/tag/novel20-v1.0.0" rel="noopener" target="_blank">Free releases novel20-v1.0.0</a>
        <a class="btn" href="https://github.com/tehygh-hue/pipedream-n8n-mcp" rel="noopener" target="_blank">MCP install (GitHub)</a>
      </div>
    </div>
    <div class="cta-col">
      <h2>2 · Upgrade when you need more</h2>
      <p>1 B2B API LIVE on API.market now (OFAC Sanctions Screening · Free → Pro $19/mo → Ultra $49/mo), 11 more In Review · 5 Apify Actors live (pay-per-event) · paid packs (checkout opening soon).</p>
      <div class="actions">
        <a class="btn primary" href="https://api.market/store/workflowrefugee/ofac-sanctions-screening" rel="noopener" target="_blank">OFAC API · LIVE on API.market</a>
        <a class="btn" href="https://apify.com/ecru_jaguar" rel="noopener" target="_blank">Apify Store · live</a>
        <a class="btn" href="https://github.com/tehygh-hue/b2b-api-mcp-hub/issues/1" rel="noopener" target="_blank">Paid pack waitlist →</a>
        <a class="btn" href="#cards">Browse paid assets</a>
      </div>
    </div>
  </section>

  <section class="controls" aria-label="Search and filters">
    <label class="search">
      <span aria-hidden="true">🔎</span>
      <input id="q" type="search" placeholder="Search APIs, actors, MCP tools, tags… (e.g. OFAC, recall, EOL, n8n)" autocomplete="off">
    </label>
    <div class="filters" id="filters" role="group" aria-label="Filter by asset type"></div>
  </section>
  <div class="count-line" id="countLine"></div>

  <section class="cards" id="cards" aria-live="polite">__CARDS__</section>
  <div class="empty" id="empty" hidden>No assets match your search.</div>

  <footer>
    <p><strong>Verified:</strong> __UPDATED__ · 12 B2B APIs live on Render (FastAPI · OpenAPI 3.1 · Swagger <code>/docs</code>) · <strong>1 API LIVE on API.market</strong> (<a href="https://api.market/store/workflowrefugee/ofac-sanctions-screening" rel="noopener">OFAC Sanctions Screening</a>, approved 2026-12-25) · 11 API.market listings <em>In Review</em> · 5 Apify Actors live on the Apify Store · 2 MCP servers built and tested, release v1.0.2 (npm publish pending) · 5 free releases / Agent Skills on <a href="https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/tag/novel20-v1.0.0" rel="noopener">GitHub Release novel20-v1.0.0</a> · Pipedream→n8n kit live.</p>
    <p><strong>Free Creator Packs:</strong> 5 original packs (80 SVG icons &amp; badges, 10 low-poly 3D desk props, 200 JLPT N2/N1 Anki cards, 2 small-business Excel templates, 10 cinema 3D LUTs) — free direct download, no signup, at <a href="free-packs/">/free-packs/</a> (GitHub Release <a href="https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/tag/free-packs-v1.0.0" rel="noopener">free-packs-v1.0.0</a>).</p>
    <p><strong>Honest status:</strong> only the OFAC Sanctions Screening API is approved and purchasable on API.market (its store page returns 200 and its MCP endpoint is live). The other 11 store previews return HTTP 404 to <code>curl</code> and their auto-generated MCP endpoints return 404 (<code>-32001</code>) until each listing is approved. Render free instances sleep after ~15 min idle (first call can take 30–60 s).</p>
    <p>No API keys, payment data, private emails or internal paths are stored on this page. Independent products — not affiliated with Pipedream, Workday, n8n, Apify, API.market, FDA, CPSC, NHTSA, SEC, OFAC, NWS or USGS. Informational data only, not legal or financial advice.</p>
    <p class="kv">Machine-readable: <a href="apis.json">apis.json</a> · <a href="llms.txt">llms.txt</a> · <a href="llms-full.txt">llms-full.txt</a> · <a href="sitemap.xml">sitemap.xml</a> · <a href="__REPO__" rel="noopener">source on GitHub</a></p>
  </footer>
</main>

<script id="hub-data" type="application/json">__DATA__</script>
<script>
(function(){
  "use strict";
  var DATA = JSON.parse(document.getElementById("hub-data").textContent);
  var items = DATA.items;
  var activeFilter = "all";
  var qEl = document.getElementById("q");
  var cardsEl = document.getElementById("cards");
  var filtersEl = document.getElementById("filters");
  var statsEl = document.getElementById("stats");
  var countEl = document.getElementById("countLine");
  var emptyEl = document.getElementById("empty");

  function esc(s){
    return String(s).replace(/[&<>"']/g, function(c){
      return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c];
    });
  }
  function badge(text, cls){ return '<span class="badge ' + (cls||"") + '">' + esc(text) + '</span>'; }

  var typeLabels = { api: "B2B API", actor: "Apify Actor", mcp: "MCP Server", automation: "Automation", release: "Free Release" };
  var filters = [
    {id:"all", label:"All", count: items.length},
    {id:"api", label:"B2B APIs", count: items.filter(function(i){return i.type==="api";}).length},
    {id:"actor", label:"Apify Actors", count: items.filter(function(i){return i.type==="actor";}).length},
    {id:"mcp", label:"MCP Servers", count: items.filter(function(i){return i.type==="mcp";}).length},
    {id:"automation", label:"Automation", count: items.filter(function(i){return i.type==="automation";}).length},
    {id:"release", label:"Free Releases", count: items.filter(function(i){return i.type==="release";}).length}
  ];
  function countOf(id){ for (var k = 0; k < filters.length; k++) { if (filters[k].id === id) return filters[k].count; } return 0; }

  statsEl.innerHTML = [
    ['<b>' + countOf("api") + '</b> B2B APIs'],
    ['<b>' + countOf("actor") + '</b> Apify Actors'],
    ['<b>' + countOf("mcp") + '</b> MCP Servers'],
    ['<b>' + countOf("automation") + '</b> Automation packs'],
    ['<b>' + countOf("release") + '</b> Free releases &amp; skills'],
    ['<b>' + items.reduce(function(n,i){return n + (i.endpoints ? i.endpoints.length : 0);}, 0) + '</b> documented endpoints']
  ].map(function(x){ return '<span class="stat">' + x[0] + '</span>'; }).join('');

  filtersEl.innerHTML = filters.map(function(f){
    return '<button type="button" class="filter" data-filter="' + f.id + '" aria-pressed="' + (f.id==="all") + '">' + esc(f.label) + ' (' + f.count + ')</button>';
  }).join('');

  function copyText(text, btn){
    function done(){ var o = btn.textContent; btn.textContent = "✓ Copied"; btn.classList.add("copied"); setTimeout(function(){ btn.textContent = o; btn.classList.remove("copied"); }, 1600); }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, function(){ fallback(); });
    } else { fallback(); }
    function fallback(){
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly",""); ta.style.position="fixed"; ta.style.opacity="0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); done(); } catch(e){}
      document.body.removeChild(ta);
    }
  }
  function codeBlock(id, text, label){
    return '<details class="curl"' + (id ? ' id="' + id + '"' : '') + '><summary>' + esc(label||"Sample curl") + '</summary>' +
      '<div class="code-wrap"><button type="button" class="btn code-copy" data-copy="' + id + '-code">Copy</button>' +
      '<pre class="code" id="' + id + '-code">' + esc(text) + '</pre></div></details>';
  }
  function endpointTable(eps){
    if (!eps || !eps.length) return "";
    return '<div class="section-label">Endpoints</div><table class="ep"><tbody>' + eps.map(function(e){
      return '<tr><td class="method"><span class="m ' + esc(e.method) + '">' + esc(e.method) + '</span></td>' +
        '<td><code>' + esc(e.path) + '</code> <span class="op">' + esc(e.operationId) + '</span><br><span class="sum">' + esc(e.summary) + '</span></td></tr>';
    }).join('') + '</tbody></table>';
  }

  function renderCard(it){
    var h = '<article class="card" id="' + esc(it.id) + '" data-type="' + esc(it.type) + '">';
    var badges = badge(typeLabels[it.type], "type-" + it.type);
    if (it.type === "api") {
      badges += badge("Render · live", "live") + (it.status.apiMarketLive ? badge("API.market · LIVE NOW", "live") : badge("API.market · In Review", "pending")) + badge(it.category);
      h += '<div class="card-head"><h2>' + esc(it.name) + '</h2><div class="badges">' + badges + '</div></div>';
      h += '<p class="tagline">' + esc(it.tagline) + '</p>';
      h += '<p class="desc">' + esc(it.description) + '</p>';
      h += '<div class="tags">' + it.tags.map(function(t){return '<span class="tag">' + esc(t) + '</span>';}).join('') + '</div>';
      h += endpointTable(it.endpoints);
      h += '<div class="section-label">Pricing (API.market)</div><div class="plans">' + it.pricing.map(function(p){
        return '<div class="plan"><div class="pname">' + esc(p.plan) + '</div><div class="pprice">' + esc(p.price) + '<span>' + esc(p.period) + '</span></div><div class="pq">' + esc(p.quota) + '</div><div class="pn">' + esc(p.note) + '</div></div>';
      }).join('') + '</div>';
      h += '<div class="actions">' +
        (it.status.apiMarketLive
          ? '<a class="btn primary" href="' + esc(it.apiMarketURL) + '" rel="noopener" target="_blank">Subscribe on API.market · LIVE →</a>' +
            '<a class="btn" href="' + esc(it.docsURL) + '" rel="noopener" target="_blank">Swagger /docs</a>'
          : '<a class="btn primary" href="' + esc(it.docsURL) + '" rel="noopener" target="_blank">Swagger /docs</a>' +
            '<a class="btn" href="' + esc(it.apiMarketURL) + '" rel="noopener" target="_blank">API.market listing (In Review)</a>') +
        '<a class="btn" href="' + esc(it.openapiURL) + '" rel="noopener" target="_blank">openapi.json</a>' +
        '<a class="btn" href="' + esc(it.githubURL) + '" rel="noopener" target="_blank">GitHub</a>' +
        '<a class="btn" href="' + esc(it.healthURL) + '" rel="noopener" target="_blank">/health</a>' +
        '<button type="button" class="btn" data-copy="' + esc(it.id) + '-curl">Copy curl</button>' +
        '<button type="button" class="btn ghost" data-copy-text="' + esc(it.mcpURL) + '">Copy MCP endpoint</button>' +
        '</div>';
      h += codeBlock(it.id + "-curl", it.curl, "Sample curl · POST/GET with $API_MARKET_KEY");
      h += '<div class="note">API.market status: ' + esc(it.status.apiMarket) + '. MCP: ' + esc(it.status.mcp) + ' — <span class="kv">' + esc(it.mcpURL) + '</span></div>';
    } else if (it.type === "actor") {
      badges += badge("Apify Store · live", "live");
      h += '<div class="card-head"><h2>' + esc(it.name) + '</h2><div class="badges">' + badges + '</div></div>';
      h += '<p class="desc">' + esc(it.description) + '</p>';
      h += '<div class="tags">' + it.tags.map(function(t){return '<span class="tag">' + esc(t) + '</span>';}).join('') + '</div>';
      h += '<div class="section-label">Pay-per-event pricing</div><div class="plans">' +
        '<div class="plan"><div class="pname">Actor start</div><div class="pprice">' + esc(it.pricing.start) + '</div><div class="pn">One-time per run</div></div>' +
        '<div class="plan"><div class="pname">Per result</div><div class="pprice">' + esc(it.pricing.item) + '</div><div class="pn">' + esc(it.pricing.per_1000) + '</div></div>' +
        '</div>';
      h += '<div class="actions">' +
        '<a class="btn primary" href="' + esc(it.storeURL) + '" rel="noopener" target="_blank">Open on Apify Store</a>' +
        '<a class="btn" href="' + esc(it.githubURL) + '" rel="noopener" target="_blank">GitHub</a>' +
        '<button type="button" class="btn" data-copy="' + esc(it.id) + '-curl">Copy run curl</button>' +
        '</div>';
      h += codeBlock(it.id + "-curl", it.curl, "Run synchronously via Apify API (needs $APIFY_TOKEN) · input: " + JSON.stringify(it.sampleInput));
    } else if (it.type === "mcp") {
      badges += badge("GitHub · public", "live") + badge("Glama · claimed", "live") + badge("npm publish pending", "pending");
      h += '<div class="card-head"><h2>' + esc(it.name) + '</h2><div class="badges">' + badges + '</div></div>';
      h += '<p class="desc">' + esc(it.description) + '</p>';
      h += '<div class="section-label">Tools (' + it.tools.length + ')</div><ul class="tools">' + it.tools.map(function(t){return '<li><code>' + esc(t) + '</code></li>';}).join('') + '</ul>';
      h += '<div class="section-label">Install</div>' +
        '<div class="plans"><div class="plan"><div class="pname">Install from GitHub (works now)</div><div class="pq"><code>' + esc(it.install) + '</code></div><div class="pn">npm <code>' + esc(it.package) + '</code> pending · Upstream: ' + esc(it.upstream) + '</div></div></div>';
      h += '<div class="actions">' +
        '<a class="btn primary" href="' + esc(it.glamaURL) + '" rel="noopener" target="_blank">Glama listing</a>' +
        '<a class="btn" href="' + esc(it.githubURL) + '" rel="noopener" target="_blank">GitHub</a>' +
        '<button type="button" class="btn" data-copy="' + esc(it.id) + '-cmd">Copy install command</button>' +
        '<button type="button" class="btn ghost" data-copy-text="' + esc(it.httpMode) + '">Copy HTTP mode</button>' +
        '</div>';
      h += codeBlock(it.id + "-cmd", it.install + "\n\n# After npm publish: " + it.npmInstall + "\n\n# Streamable HTTP (stateless): POST /mcp, GET /health\n" + it.httpMode, "npx install command (stdio + Streamable HTTP)");
      h += '<div class="note">' + esc(it.status) + '</div>';
    } else if (it.type === "automation") {
      badges += badge(it.siteURL ? "Web tool · live" : "GitHub · live", "live");
      h += '<div class="card-head"><h2>' + esc(it.name) + '</h2><div class="badges">' + badges + '</div></div>';
      h += '<p class="desc">' + esc(it.description) + '</p>';
      h += '<div class="tags">' + it.tags.map(function(t){return '<span class="tag">' + esc(t) + '</span>';}).join('') + '</div>';
      if (it.siteURL || it.githubURL) {
        h += '<div class="actions">' +
          (it.siteURL ? '<a class="btn primary" href="' + esc(it.siteURL) + '" rel="noopener" target="_blank">Open live tool</a>' : '') +
          (it.githubURL ? '<a class="btn" href="' + esc(it.githubURL) + '" rel="noopener" target="_blank">GitHub</a>' : '') +
          '</div>';
      }
      if (it.packs && it.packs.length) {
        h += '<div class="section-label">Paid packs (checkout opening soon)</div><div class="tier-row">' + it.packs.map(function(t){
          return '<span class="tier"><b>' + esc(t.price) + '</b> ' + esc(t.name) + '</span>';
        }).join('') + '</div>';
      }
      if (it.waitlist) {
        h += '<div class="actions"><a class="btn primary" href="' + esc(it.waitlist) + '" rel="noopener" target="_blank">Join paid pack waitlist →</a></div>';
      }
      if (it.note) h += '<div class="note">' + esc(it.note) + '</div>';
    } else {
      badges += badge(it.kind) + badge("GitHub Release · live", "live");
      h += '<div class="card-head"><h2>' + esc(it.name) + '</h2><div class="badges">' + badges + '</div></div>';
      h += '<p class="desc">' + esc(it.description) + '</p>';
      h += '<div class="tags">' + it.tags.map(function(t){return '<span class="tag">' + esc(t) + '</span>';}).join('') + '</div>';
      h += '<div class="actions">' + it.links.map(function(l){
        return '<a class="btn' + (l.primary ? ' primary' : '') + '" href="' + esc(l.url) + '" rel="noopener" target="_blank">' + esc(l.label) + '</a>';
      }).join('') + '</div>';
      if (it.cmd) h += codeBlock(it.id + '-cmd', it.cmd, "Install / download");
      if (it.note) h += '<div class="note">' + esc(it.note) + '</div>';
      h += '<div class="cta-line">Need more? <a href="#cards">12 B2B APIs</a> · <a href="https://apify.com/ecru_jaguar" rel="noopener" target="_blank">5 Apify Actors</a> · <a href="https://github.com/tehygh-hue/b2b-api-mcp-hub/issues/1" rel="noopener" target="_blank">Paid pack waitlist →</a></div>';
    }
    h += '</article>';
    return h;
  }

  cardsEl.innerHTML = items.map(renderCard).join('');

  function apply(){
    var q = (qEl.value || "").trim().toLowerCase();
    var visible = 0;
    var terms = q ? q.split(/\s+/) : [];
    items.forEach(function(it){
      var el = document.getElementById(it.id);
      var okType = activeFilter === "all" || it.type === activeFilter;
      var hay = it.searchText || "";
      var okQ = terms.every(function(t){ return hay.indexOf(t) !== -1; });
      var show = okType && okQ;
      el.classList.toggle("hidden", !show);
      if (show) visible++;
    });
    countEl.textContent = "Showing " + visible + " of " + items.length + " assets" + (q ? " · query: “" + q + "”" : "");
    emptyEl.hidden = visible !== 0;
  }

  filtersEl.addEventListener("click", function(ev){
    var b = ev.target.closest(".filter");
    if (!b) return;
    activeFilter = b.getAttribute("data-filter");
    Array.prototype.forEach.call(filtersEl.querySelectorAll(".filter"), function(x){
      x.setAttribute("aria-pressed", String(x === b));
    });
    apply();
  });
  qEl.addEventListener("input", apply);

  document.addEventListener("click", function(ev){
    var b = ev.target.closest("[data-copy], [data-copy-text]");
    if (!b) return;
    var text = b.getAttribute("data-copy-text");
    if (!text) {
      var el = document.getElementById(b.getAttribute("data-copy"));
      text = el ? el.textContent : "";
    }
    copyText(text, b);
  });

  // Theme toggle
  var themeBtn = document.getElementById("themeBtn");
  var saved = null;
  try { saved = localStorage.getItem("hub-theme"); } catch(e){}
  if (saved) document.documentElement.setAttribute("data-theme", saved);
  themeBtn.addEventListener("click", function(){
    var cur = document.documentElement.getAttribute("data-theme");
    var isLight = cur === "light" || (!cur && window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches);
    var next = isLight ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", next);
    try { localStorage.setItem("hub-theme", next); } catch(e){}
  });

  apply();
})();
</script>
</body>
</html>
"""


def build_llms_txt(api_recs, actor_recs, mcp_recs, auto_recs, release_recs=()) -> str:
    lines = [
        "# B2B API & MCP Hub",
        "",
        "> Searchable catalog of production B2B APIs (OpenAPI 3.1 + MCP-ready), Apify Actors, MCP servers and automation packs from tehygh-hue. "
        "Includes Swagger docs, pricing (Free / Pro / Ultra), MCP endpoints and copy-ready sample curl for every API.",
        "",
        f"- Site: {SITE}",
        f"- Machine-readable catalog: {SITE}apis.json",
        f"- Full detail: {SITE}llms-full.txt",
        f"- Source: {REPO}",
        f"- Updated: {UPDATED}",
        "",
        "## Conversion path (free → paid)",
        "",
        f"- Free: 5 Free Creator Packs (SVG icons, low-poly 3D, JLPT Anki, Excel templates, cinema LUTs) — {SITE}free-packs/ · GitHub Release free-packs-v1.0.0 — {REPO}/releases/tag/free-packs-v1.0.0 · Anti-Slop Agent Skills on Agensi — {AGENSI_FREE} · GitHub Release novel20-v1.0.0 — {REPO}/releases/tag/novel20-v1.0.0 · MCP servers: `npx -y github:tehygh-hue/pipedream-n8n-mcp` / `npx -y github:tehygh-hue/regulatory-recall-mcp`",
        f"- Paid: **OFAC Sanctions Screening API — LIVE on API.market now** ({OFAC_LIVE_URL}) · Free $0 (50 calls HARD) → Pro $19/mo → Ultra $49/mo · PAYG $0.0228/call. The other 11 B2B APIs are In Review. · 5 Apify Actors live — {APIFY_STORE} · Paid packs waitlist — {WAITLIST_URL}",
        "",
        "## B2B APIs (12)",
        "",
    ]
    for r in api_recs:
        ops = [e["operationId"] for e in r["endpoints"] if e["operationId"] and e["operationId"] not in ("service_index",)]
        lines.append(
            f"- [{r['name']}]({r['docsURL']}): {r['description']} "
            f"Pricing: Free trial $0 ({r['pricing'][0]['quota']}, HARD), Pro $19 (1,000 req/mo), Ultra $49 (5,000 req/mo). "
            f"API.market: {r['apiMarketURL']} ({'**LIVE — subscribe now**' if r['status'].get('apiMarketLive') else 'In Review'}) · MCP: {r['mcpURL']} ({'LIVE' if r['status'].get('apiMarketLive') else '404 until approved'}) · "
            f"Tools: {', '.join(ops)} · GitHub: {r['githubURL']}"
        )
    lines += ["", "## Apify Actors (5)", ""]
    for r in actor_recs:
        lines.append(
            f"- [{r['name']}]({r['storeURL']}): {r['description']} "
            f"PPE: {r['pricing']['start']} + {r['pricing']['item']} ({r['pricing']['per_1000']}). GitHub: {r['githubURL']}"
        )
    lines += ["", "## MCP Servers (2)", ""]
    for r in mcp_recs:
        lines.append(
            f"- [{r['name']}]({r['glamaURL']}): {r['description']} "
            f"Tools: {', '.join(r['tools'])}. Install from GitHub: `{r['install']}` (npm `{r['package']}` pending: `{r['npmInstall']}`). "
            f"Glama: {r['glamaURL']} ({r['glamaNote']}) · Release v{r['latestVersion']}: {r['releaseURL']} · GitHub: {r['githubURL']} · Status: GitHub public, Glama claimed, npm publish pending."
        )
    lines += ["", "## Automation Tools & Packs (2)", ""]
    for r in auto_recs:
        extra = ""
        if r["packs"]:
            extra = " Paid packs (checkout opening soon): " + " · ".join(f"{t['price']} {t['name']}" for t in r["packs"]) + f" — waitlist: {r['waitlist']}"
        if r["note"]:
            extra += " " + r["note"]
        lines.append(f"- [{r['name']}]({r['siteURL'] or r['githubURL']}): {r['description']}{extra}")
    lines += ["", "## Free Releases & Agent Skills (5)", ""]
    for r in release_recs:
        links = " · ".join(f"{l['label']}: {l['url']}" for l in r["links"])
        lines.append(f"- [{r['name']}]({r['links'][0]['url']}): {r['description']} {r['kind']}. {links}. Note: {r['note']}")
    lines += [
        "",
        "## Status notes",
        "",
        "- All 12 B2B APIs are live on Render free tier (FastAPI, Swagger at /docs, OpenAPI at /openapi.json). Idle instances sleep after ~15 min; first call can take 30–60 s.",
        "- API.market: **US Sanctions & OFAC SDN Screening API is LIVE** (approved 2026-12-25): store page 200, MCP endpoint live at https://prod.api.market/api/mcp/workflowrefugee/ofac-sanctions-screening (key header x-api-market-key). The other 11 listings are In Review — their store preview URLs return HTTP 404 to curl and auto-generated MCP endpoints return HTTP 404 (-32001) until approved.",
        "- The 2 MCP servers are public on GitHub and claimed on Glama (TDQS 4.1/5 (A), Discovery 83%); release v1.0.1 was published 2026-12-24 (Glama auto-release; the Glama page still shows v1.0.0 until its next build). npm publish is pending, so install from GitHub: `npx -y github:tehygh-hue/pipedream-n8n-mcp` / `npx -y github:tehygh-hue/regulatory-recall-mcp`.",
        "- Free releases (GitHub Release novel20-v1.0.0, 2026-12-24): AI Coding Bugfix Sample dataset, JSON Diff Lens VS Code extension, Daily Metrics Note Obsidian plugin, Discord Alert Bot. Anti-Slop Agent Skills is live on Agensi, RuleSell and AIMarket24 (AIMX in review); technical write-up on Hashnode.",
        "",
    ]
    return "\n".join(lines)


def build_llms_full(api_recs, actor_recs, mcp_recs, auto_recs, release_recs=()) -> str:
    out = [
        "# B2B API & MCP Hub — full catalog",
        "",
        f"Site: {SITE} · Catalog JSON: {SITE}apis.json · Source: {REPO} · Updated: {UPDATED}",
        "",
        "Use this file when you need complete endpoint lists, pricing, sample requests and known limits.",
        "",
        "# Part 0 — Start free → upgrade",
        "",
        f"- **5 Free Creator Packs (free direct download, no signup):** {SITE}free-packs/ · GitHub Release free-packs-v1.0.0 — {REPO}/releases/tag/free-packs-v1.0.0",
        f"- **Free Agent Skills (live on Agensi):** {AGENSI_FREE}",
        f"- **Free releases (GitHub Release novel20-v1.0.0):** {REPO}/releases/tag/novel20-v1.0.0",
        "- **Free MCP servers (install from GitHub):** `npx -y github:tehygh-hue/pipedream-n8n-mcp` · `npx -y github:tehygh-hue/regulatory-recall-mcp`",
        f"- **Paid API LIVE NOW (1):** US Sanctions & OFAC SDN Screening API — {OFAC_LIVE_URL} · Free $0 (50 calls HARD) → Pro $19/mo → Ultra $49/mo · PAYG $0.0228/call — see Part 1 #1",
        "- **Paid APIs In Review (11):** Free trial → Pro $19/mo → Ultra $49/mo — see Part 1",
        f"- **Paid Actors (5, live now):** {APIFY_STORE}",
        f"- **Paid packs waitlist:** {WAITLIST_URL}",
        "",
        "---",
        "",
        "# Part 1 — B2B APIs (12)",
        "",
    ]
    for i, r in enumerate(api_recs, 1):
        out += [
            f"## {i}. {r['name']}",
            "",
            f"- **Slug:** `{r['slug']}`",
            f"- **Category:** {r['category']}",
            f"- **One-liner:** {r['description']}",
            f"- **Tagline:** {r['tagline']}",
            f"- **Base URL:** {r['baseURL']}",
            f"- **Swagger docs:** {r['docsURL']}",
            f"- **OpenAPI 3.1 spec:** {r['openapiURL']}",
            f"- **Health check:** {r['healthURL']}",
            (f"- **API.market:** {r['apiMarketURL']} (**LIVE — Approved · Published · purchasable now**; Free $0 50 calls HARD · Pro $19/mo 1,000 · Ultra $49/mo 5,000 · PAYG $0.0228/call)"
             if r["status"].get("apiMarketLive") else
             f"- **API.market:** {r['apiMarketURL']} (In Review; preview 404 via curl until approved)"),
            (f"- **MCP endpoint:** {r['mcpURL']} (**LIVE** — Streamable HTTP; tools ofac_screen, ofac_batch_screen, ofac_programs, health_check; key header x-api-market-key)"
             if r["status"].get("apiMarketLive") else
             f"- **MCP endpoint:** {r['mcpURL']} (auto-generated; HTTP 404 until API.market approval)"),
            f"- **GitHub:** {r['githubURL']}",
            f"- **Tags:** {', '.join(r['tags'])}",
            "",
            "### Endpoints",
            "",
            "| Method | Path | operationId (MCP tool) | Summary |",
            "| --- | --- | --- | --- |",
        ]
        for e in r["endpoints"]:
            out.append(f"| {e['method']} | `{e['path']}` | `{e['operationId']}` | {e['summary']} |")
        out += ["", "### Pricing (API.market)", "", "| Plan | Price | Quota | Notes |", "| --- | --- | --- | --- |"]
        for p in r["pricing"]:
            out.append(f"| {p['plan']} | {p['price']}{p['period']} | {p['quota']} | {p['note']} |")
        out += ["", "### Sample request", "", "```bash", r["curl"], "```", "", "---", ""]
    out += ["# Part 2 — Apify Actors (5)", ""]
    for i, r in enumerate(actor_recs, 1):
        out += [
            f"## A{i}. {r['name']}",
            "",
            f"- **Apify Store:** {r['storeURL']}",
            f"- **Apify actor:** `{r['slug']}`",
            f"- **GitHub:** {r['githubURL']}",
            f"- **Description:** {r['description']}",
            f"- **Pricing (PPE):** {r['pricing']['start']} + {r['pricing']['item']} ({r['pricing']['per_1000']})",
            f"- **Tags:** {', '.join(r['tags'])}",
            "",
            "Sample run:",
            "",
            "```bash",
            r["curl"],
            "```",
            "",
            "Sample input:",
            "",
            "```json",
            json.dumps(r["sampleInput"], ensure_ascii=False),
            "```",
            "",
            "---",
            "",
        ]
    out += ["# Part 3 — MCP Servers (2)", ""]
    for i, r in enumerate(mcp_recs, 1):
        out += [
            f"## M{i}. {r['name']}",
            "",
            f"- **Package:** `{r['package']}` (npm publish pending; 404 on npmjs.com)",
            f"- **Description:** {r['description']}",
            f"- **Upstream:** {r['upstream']}",
            f"- **Tools:** {', '.join('`' + t + '`' for t in r['tools'])}",
            f"- **Install from GitHub (works now):** `{r['install']}`",
            f"- **Install after npm publish:** `{r['npmInstall']}`",
            f"- **Glama listing (claimed; {r['glamaNote']}):** {r['glamaURL']}",
            f"- **Latest release:** v{r['latestVersion']} — {r['releaseURL']}",
            f"- **GitHub:** {r['githubURL']}",
            f"- **Streamable HTTP:** `{r['httpMode']}` (POST /mcp, GET /health)",
            f"- **Status:** {r['status']}",
            "",
            "---",
            "",
        ]
    out += ["# Part 4 — Automation tools & packs (2)", ""]
    for i, r in enumerate(auto_recs, 1):
        out += [f"## T{i}. {r['name']}", "", f"- **Description:** {r['description']}"]
        if r["siteURL"]:
            out.append(f"- **Live site:** {r['siteURL']}")
        if r["githubURL"]:
            out.append(f"- **GitHub:** {r['githubURL']}")
        for t in r["packs"]:
            out.append(f"- **{t['price']}** ({t['name']})")
        if r.get("waitlist"):
            out.append(f"- **Paid pack waitlist:** {r['waitlist']}")
        if r["note"]:
            out.append(f"- **Note:** {r['note']}")
        out += [f"- **Tags:** {', '.join(r['tags'])}", "", "---", ""]
    out += ["# Part 5 — Free releases & Agent Skills (5)", ""]
    for i, r in enumerate(release_recs, 1):
        out += [
            f"## R{i}. {r['name']}",
            "",
            f"- **Kind:** {r['kind']}",
            f"- **Description:** {r['description']}",
        ]
        for l in r["links"]:
            out.append(f"- **{l['label']}:** {l['url']}")
        if r.get("cmd"):
            out += ["", "```bash", r["cmd"], "```", ""]
        if r.get("note"):
            out.append(f"- **Note:** {r['note']}")
        out += [f"- **Tags:** {', '.join(r['tags'])}", "", "---", ""]
    out += [
        "# Status & honest limits",
        "",
        "- Render free tier: services sleep after ~15 min idle; first request can take 30–60 s (HTTP 502 may occur on the first attempt — retry once).",
        "- API.market: **1 LIVE — US Sanctions & OFAC SDN Screening API** (approved 2026-12-25; store page 200; MCP endpoint live; gateway `/api/v1/workflowrefugee/ofac-sanctions-screening/...` reads the key from `x-api-market-key`). The other 11 listings are In Review (as of 2026-12-25): their store preview URLs return 404 to curl and MCP endpoints return 404 `-32001 No API is served at ...` until approval. All gateway routes respond 400 without an API.market key.",
        "- MCP servers: built, unit-tested (19/19) and protocol smoke-tested (24/24) on 2026-12-23; npm registry returns 404 for both packages until published.",
        "- No API keys, payment data, private emails or internal paths are published here.",
        "",
    ]
    return "\n".join(out)


def build_apis_json(api_recs, actor_recs, mcp_recs, auto_recs, release_recs=()) -> dict:
    return {
        "name": "B2B API & MCP Hub",
        "description": "Searchable catalog of production B2B APIs, Apify Actors, MCP servers, automation packs and free open-source releases / Agent Skills.",
        "url": SITE,
        "repo": REPO,
        "specificationVersion": "1.0",
        "created": "2026-12-23",
        "modified": UPDATED,
        "license": "MIT",
        "stats": {
            "apis": len(api_recs),
            "apifyActors": len(actor_recs),
            "mcpServers": len(mcp_recs),
            "automation": len(auto_recs),
            "releases": len(release_recs),
            "totalAssets": len(api_recs) + len(actor_recs) + len(mcp_recs) + len(auto_recs) + len(release_recs),
            "documentedEndpoints": sum(len(r["endpoints"]) for r in api_recs),
        },
        "apis": [
            {
                "id": r["id"], "name": r["name"], "slug": r["slug"], "description": r["description"],
                "tagline": r["tagline"], "category": r["category"], "tags": r["tags"],
                "baseURL": r["baseURL"], "docs": r["docsURL"], "openapi": r["openapiURL"],
                "health": r["healthURL"], "apiMarket": r["apiMarketURL"], "mcp": r["mcpURL"],
                "github": r["githubURL"], "status": r["status"], "pricing": r["pricing"],
                "operations": [{"method": e["method"], "path": e["path"], "operationId": e["operationId"], "summary": e["summary"]} for e in r["endpoints"]],
                "x-curl-sample": r["curl"],
            } for r in api_recs
        ],
        "apifyActors": [
            {
                "id": r["id"], "name": r["name"], "actor": r["slug"], "store": r["storeURL"],
                "github": r["githubURL"], "description": r["description"], "tags": r["tags"],
                "pricing": r["pricing"], "x-sample-input": r["sampleInput"], "x-run-curl": r["curl"],
            } for r in actor_recs
        ],
        "mcpServers": [
            {
                "id": r["id"], "name": r["name"], "package": r["package"], "description": r["description"],
                "tools": r["tools"], "upstream": r["upstream"], "install": r["install"],
                "npmInstall": r["npmInstall"], "httpMode": r["httpMode"], "status": r["status"],
                "github": r["githubURL"], "glama": r["glamaURL"], "release": r.get("releaseURL"),
                "latestVersion": r.get("latestVersion"), "glamaNote": r.get("glamaNote"),
            } for r in mcp_recs
        ],
        "automation": [
            {
                "id": r["id"], "name": r["name"], "description": r["description"], "site": r["siteURL"],
                "github": r["githubURL"], "packs": r["packs"], "waitlist": r["waitlist"], "note": r["note"], "tags": r["tags"],
            } for r in auto_recs
        ],
        "releases": [
            {
                "id": r["id"], "name": r["name"], "description": r["description"], "kind": r["kind"],
                "links": r["links"], "cmd": r["cmd"], "note": r["note"], "tags": r["tags"],
            } for r in release_recs
        ],
    }


def _esc(s) -> str:
    return html.escape(str(s), quote=True)


def _static_code_block(block_id: str, text: str, label: str) -> str:
    return (f'<details class="curl" id="{_esc(block_id)}"><summary>{_esc(label)}</summary>'
            f'<div class="code-wrap"><button type="button" class="btn code-copy" data-copy="{_esc(block_id)}-code">Copy</button>'
            f'<pre class="code" id="{_esc(block_id)}-code">{_esc(text)}</pre></div></details>')


def _static_card(it: dict) -> str:
    """Server-side rendered card so non-JS crawlers and AI agents see every asset."""
    t = it["type"]
    type_label = {"api": "B2B API", "actor": "Apify Actor", "mcp": "MCP Server", "automation": "Automation", "release": "Free Release"}[t]
    badges = f'<span class="badge type-{_esc(t)}">{_esc(type_label)}</span>'
    h = [f'<article class="card" id="{_esc(it["id"])}" data-type="{_esc(t)}">']
    if t == "api":
        badges += ('<span class="badge live">Render · live</span>'
                   + ('<span class="badge live">API.market · LIVE NOW</span>' if it["status"].get("apiMarketLive")
                      else '<span class="badge pending">API.market · In Review</span>')
                   + f'<span class="badge">{_esc(it["category"])}</span>')
        h.append(f'<div class="card-head"><h2>{_esc(it["name"])}</h2><div class="badges">{badges}</div></div>')
        h.append(f'<p class="tagline">{_esc(it["tagline"])}</p>')
        h.append(f'<p class="desc">{_esc(it["description"])}</p>')
        h.append('<div class="tags">' + "".join(f'<span class="tag">{_esc(x)}</span>' for x in it["tags"]) + '</div>')
        rows = []
        for e in it["endpoints"]:
            rows.append(f'<tr><td class="method"><span class="m {_esc(e["method"])}">{_esc(e["method"])}</span></td>'
                        f'<td><code>{_esc(e["path"])}</code> <span class="op">{_esc(e["operationId"])}</span><br>'
                        f'<span class="sum">{_esc(e["summary"])}</span></td></tr>')
        h.append('<div class="section-label">Endpoints</div><table class="ep"><tbody>' + "".join(rows) + '</tbody></table>')
        plans = "".join(
            f'<div class="plan"><div class="pname">{_esc(p["plan"])}</div>'
            f'<div class="pprice">{_esc(p["price"])}<span>{_esc(p["period"])}</span></div>'
            f'<div class="pq">{_esc(p["quota"])}</div><div class="pn">{_esc(p["note"])}</div></div>'
            for p in it["pricing"])
        h.append('<div class="section-label">Pricing (API.market)</div><div class="plans">' + plans + '</div>')
        if it["status"].get("apiMarketLive"):
            api_btns = (f'<a class="btn primary" href="{_esc(it["apiMarketURL"])}" rel="noopener" target="_blank">Subscribe on API.market · LIVE →</a>'
                        f'<a class="btn" href="{_esc(it["docsURL"])}" rel="noopener" target="_blank">Swagger /docs</a>')
        else:
            api_btns = (f'<a class="btn primary" href="{_esc(it["docsURL"])}" rel="noopener" target="_blank">Swagger /docs</a>'
                        f'<a class="btn" href="{_esc(it["apiMarketURL"])}" rel="noopener" target="_blank">API.market listing (In Review)</a>')
        h.append('<div class="actions">'
                 + api_btns +
                 f'<a class="btn" href="{_esc(it["openapiURL"])}" rel="noopener" target="_blank">openapi.json</a>'
                 f'<a class="btn" href="{_esc(it["githubURL"])}" rel="noopener" target="_blank">GitHub</a>'
                 f'<a class="btn" href="{_esc(it["healthURL"])}" rel="noopener" target="_blank">/health</a>'
                 f'<button type="button" class="btn" data-copy="{_esc(it["id"])}-curl">Copy curl</button>'
                 f'<button type="button" class="btn ghost" data-copy-text="{_esc(it["mcpURL"])}">Copy MCP endpoint</button>'
                 '</div>')
        h.append(_static_code_block(it["id"] + "-curl", it["curl"], "Sample curl · POST/GET with $API_MARKET_KEY"))
        h.append(f'<div class="note">API.market status: {_esc(it["status"]["apiMarket"])}. MCP: {_esc(it["status"]["mcp"])} — '
                 f'<span class="kv">{_esc(it["mcpURL"])}</span></div>')
    elif t == "actor":
        badges += '<span class="badge live">Apify Store · live</span>'
        h.append(f'<div class="card-head"><h2>{_esc(it["name"])}</h2><div class="badges">{badges}</div></div>')
        h.append(f'<p class="desc">{_esc(it["description"])}</p>')
        h.append('<div class="tags">' + "".join(f'<span class="tag">{_esc(x)}</span>' for x in it["tags"]) + '</div>')
        h.append('<div class="section-label">Pay-per-event pricing</div><div class="plans">'
                 f'<div class="plan"><div class="pname">Actor start</div><div class="pprice">{_esc(it["pricing"]["start"])}</div>'
                 '<div class="pn">One-time per run</div></div>'
                 f'<div class="plan"><div class="pname">Per result</div><div class="pprice">{_esc(it["pricing"]["item"])}</div>'
                 f'<div class="pn">{_esc(it["pricing"]["per_1000"])}</div></div></div>')
        h.append('<div class="actions">'
                 f'<a class="btn primary" href="{_esc(it["storeURL"])}" rel="noopener" target="_blank">Open on Apify Store</a>'
                 f'<a class="btn" href="{_esc(it["githubURL"])}" rel="noopener" target="_blank">GitHub</a>'
                 f'<button type="button" class="btn" data-copy="{_esc(it["id"])}-curl">Copy run curl</button></div>')
        h.append(_static_code_block(it["id"] + "-curl", it["curl"],
                                    "Run synchronously via Apify API (needs $APIFY_TOKEN) · input: " + json.dumps(it["sampleInput"], ensure_ascii=False)))
    elif t == "mcp":
        badges += ('<span class="badge live">GitHub · public</span>'
                   '<span class="badge live">Glama · claimed</span>'
                   '<span class="badge pending">npm publish pending</span>')
        h.append(f'<div class="card-head"><h2>{_esc(it["name"])}</h2><div class="badges">{badges}</div></div>')
        h.append(f'<p class="desc">{_esc(it["description"])}</p>')
        h.append(f'<div class="section-label">Tools ({len(it["tools"])})</div><ul class="tools">' +
                 "".join(f'<li><code>{_esc(x)}</code></li>' for x in it["tools"]) + '</ul>')
        h.append('<div class="section-label">Install</div><div class="plans"><div class="plan">'
                 f'<div class="pname">Install from GitHub (works now)</div><div class="pq"><code>{_esc(it["install"])}</code></div>'
                 f'<div class="pn">npm <code>{_esc(it["package"])}</code> pending · Upstream: {_esc(it["upstream"])}</div></div></div>')
        h.append('<div class="actions">'
                 f'<a class="btn primary" href="{_esc(it["glamaURL"])}" rel="noopener" target="_blank">Glama listing</a>'
                 f'<a class="btn" href="{_esc(it["githubURL"])}" rel="noopener" target="_blank">GitHub</a>'
                 f'<button type="button" class="btn" data-copy="{_esc(it["id"])}-cmd">Copy install command</button>'
                 f'<button type="button" class="btn ghost" data-copy-text="{_esc(it["httpMode"])}">Copy HTTP mode</button></div>')
        h.append(_static_code_block(it["id"] + "-cmd",
                                    it["install"] + "\n\n# After npm publish: " + it["npmInstall"] +
                                    "\n\n# Streamable HTTP (stateless): POST /mcp, GET /health\n" + it["httpMode"],
                                    "npx install command (stdio + Streamable HTTP)"))
        h.append(f'<div class="note">{_esc(it["status"])}</div>')
    elif t == "automation":
        badges += '<span class="badge live">Web tool · live</span>' if it.get("siteURL") else '<span class="badge live">GitHub · live</span>'
        h.append(f'<div class="card-head"><h2>{_esc(it["name"])}</h2><div class="badges">{badges}</div></div>')
        h.append(f'<p class="desc">{_esc(it["description"])}</p>')
        h.append('<div class="tags">' + "".join(f'<span class="tag">{_esc(x)}</span>' for x in it["tags"]) + '</div>')
        acts = []
        if it.get("siteURL"):
            acts.append(f'<a class="btn primary" href="{_esc(it["siteURL"])}" rel="noopener" target="_blank">Open live tool</a>')
        if it.get("githubURL"):
            acts.append(f'<a class="btn" href="{_esc(it["githubURL"])}" rel="noopener" target="_blank">GitHub</a>')
        if acts:
            h.append('<div class="actions">' + "".join(acts) + '</div>')
        if it.get("packs"):
            packs = "".join(f'<span class="tier"><b>{_esc(x["price"])}</b> {_esc(x["name"])}</span>'
                            for x in it["packs"])
            h.append('<div class="section-label">Paid packs (checkout opening soon)</div><div class="tier-row">' + packs + '</div>')
        if it.get("waitlist"):
            h.append('<div class="actions">'
                     f'<a class="btn primary" href="{_esc(it["waitlist"])}" rel="noopener" target="_blank">Join paid pack waitlist →</a>'
                     '</div>')
        if it.get("note"):
            h.append(f'<div class="note">{_esc(it["note"])}</div>')
    else:
        badges += f'<span class="badge">{_esc(it["kind"])}</span><span class="badge live">GitHub Release · live</span>'
        h.append(f'<div class="card-head"><h2>{_esc(it["name"])}</h2><div class="badges">{badges}</div></div>')
        h.append(f'<p class="desc">{_esc(it["description"])}</p>')
        h.append('<div class="tags">' + "".join(f'<span class="tag">{_esc(x)}</span>' for x in it["tags"]) + '</div>')
        links = "".join(
            f'<a class="btn{" primary" if l.get("primary") else ""}" href="{_esc(l["url"])}" rel="noopener" target="_blank">{_esc(l["label"])}</a>'
            for l in it["links"])
        h.append('<div class="actions">' + links + '</div>')
        if it.get("cmd"):
            h.append(_static_code_block(it["id"] + "-cmd", it["cmd"], "Install / download"))
        if it.get("note"):
            h.append(f'<div class="note">{_esc(it["note"])}</div>')
        h.append('<div class="cta-line">Need more? <a href="#cards">12 B2B APIs</a> · '
                 '<a href="https://apify.com/ecru_jaguar" rel="noopener" target="_blank">5 Apify Actors</a> · '
                 f'<a href="{_esc(WAITLIST_URL)}" rel="noopener" target="_blank">Paid pack waitlist →</a></div>')
    h.append('</article>')
    return "".join(h)


def main():
    api_recs = [api_record(a) for a in APIS]
    api_recs.sort(key=lambda r: 0 if r["status"].get("apiMarketLive") else 1)  # LIVE listing first
    actor_recs = [actor_record(a) for a in APIFY_ACTORS]
    mcp_recs = [mcp_record(m) for m in MCP_SERVERS]
    auto_recs = [automation_record(t) for t in AUTOMATION]
    release_recs = [release_record(r) for r in RELEASES]

    # sanity: every API should have 5 documented endpoints (incl. service index + health)
    for r in api_recs:
        assert r["endpoints"], f"missing openapi endpoints for {r['slug']}"

    items = api_recs + actor_recs + mcp_recs + auto_recs + release_recs
    payload = {"updated": UPDATED, "site": SITE, "repo": REPO, "items": items}
    jsonld = build_jsonld(api_recs, actor_recs, mcp_recs, auto_recs, release_recs)

    data_js = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    cards_html = "\n".join(_static_card(r) for r in items)
    html_out = (HTML_TEMPLATE
                .replace("__SITE__", SITE)
                .replace("__REPO__", REPO)
                .replace("__UPDATED__", UPDATED)
                .replace("__JSONLD__", jsonld)
                .replace("__CARDS__", cards_html)
                .replace("__DATA__", data_js))
    (ROOT / "index.html").write_text(html_out, encoding="utf-8")

    apis = build_apis_json(api_recs, actor_recs, mcp_recs, auto_recs, release_recs)
    (ROOT / "apis.json").write_text(json.dumps(apis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "llms.txt").write_text(build_llms_txt(api_recs, actor_recs, mcp_recs, auto_recs, release_recs) + "\n", encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(build_llms_full(api_recs, actor_recs, mcp_recs, auto_recs, release_recs) + "\n", encoding="utf-8")

    sitemap = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f"  <url><loc>{SITE}</loc><lastmod>{UPDATED}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>",
        f"  <url><loc>{SITE}llms.txt</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}llms-full.txt</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}apis.json</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}free-packs/</loc><lastmod>{UPDATED}</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>",
        f"  <url><loc>{SITE}free-packs/free-packs.json</loc><lastmod>{UPDATED}</lastmod><priority>0.6</priority></url>",
        f"  <url><loc>{SITE}free-packs/svg-icons/</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}free-packs/low-poly-desk-props/</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}free-packs/jlpt-anki/</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}free-packs/small-business-spreadsheets/</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        f"  <url><loc>{SITE}free-packs/cinema-lut-pack/</loc><lastmod>{UPDATED}</lastmod><priority>0.8</priority></url>",
        "</urlset>",
        "",
    ]
    (ROOT / "sitemap.xml").write_text("\n".join(sitemap), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: " + SITE + "sitemap.xml\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Built hub: {len(api_recs)} APIs ({sum(len(r['endpoints']) for r in api_recs)} endpoints), "
          f"{len(actor_recs)} actors, {len(mcp_recs)} MCP servers, {len(auto_recs)} automation items, "
          f"{len(release_recs)} free releases -> {ROOT}")


if __name__ == "__main__":
    main()
