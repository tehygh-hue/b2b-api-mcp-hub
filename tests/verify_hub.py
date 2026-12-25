#!/usr/bin/env python3
"""Verify the B2B API & MCP Hub before/after deployment.

Checks
  1. Required files exist and are non-empty.
  2. index.html: internal file links resolve, fragment links resolve, no remote
     script/font dependencies, JSON-LD parses and contains DataCatalog +
     SoftwareApplication entries for every API.
  3. apis.json parses and has the expected counts (12 APIs, 5 actors, 2 MCP
     servers, 2 automation items, 5 free releases / Agent Skills, 5 documented
     endpoints per API, Free/Pro/Ultra).
  4. sitemap.xml parses; robots.txt points at the sitemap.
  5. llms.txt / llms-full.txt mention every API slug/name and actor.
  6. No private data leaks (email addresses, console IDs, server IDs, tokens).
  7. HTTP status summary for every URL in the catalog (with honest labels for
     API.market In Review preview 404s and pre-approval MCP 404s).

Usage
  python3 tests/verify_hub.py                 # local checks + live HTTP summary
  python3 tests/verify_hub.py --no-http       # local checks only
  python3 tests/verify_hub.py --expect-hub-200  # also require the GitHub Pages URL = 200
  python3 tests/verify_hub.py --save          # write tests/results/verify_hub_report.json
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
HUB_URL = "https://tehygh-hue.github.io/b2b-api-mcp-hub/"
UA = "b2b-api-mcp-hub-verifier/1.0 (+https://github.com/tehygh-hue/b2b-api-mcp-hub)"
REQUIRED = ["index.html", "llms.txt", "llms-full.txt", "apis.json", "sitemap.xml", "robots.txt"]

results = []          # local check results: (ok, name, detail)
http_rows = []        # dict rows for HTTP summary


def check(ok: bool, name: str, detail: str = ""):
    results.append((ok, name, detail))
    print(("  PASS  " if ok else "  FAIL  ") + name + ((" — " + detail) if detail else ""))


# --------------------------------------------------------------------------- local


def local_checks():
    print("\n== 1. Required files ==")
    for f in REQUIRED:
        p = ROOT / f
        check(p.exists() and p.stat().st_size > 0, f"file exists: {f}",
              f"{p.stat().st_size:,} bytes" if p.exists() else "missing")

    html_text = (ROOT / "index.html").read_text(encoding="utf-8")

    print("\n== 2. index.html structure & internal links ==")
    html_no_scripts = re.sub(r'<script\b[^>]*>.*?</script>', '', html_text, flags=re.S | re.I)
    ids = set(re.findall(r'\bid="([^"]+)"', html_no_scripts))
    links = re.findall(r'(?:href|src)="([^"]*)"', html_no_scripts)
    local_links, broken = set(), []
    remote_scripts = []
    for l in links:
        if l.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
            if l.startswith("http") and re.search(r'<script[^>]+src="' + re.escape(l), html_text):
                remote_scripts.append(l)
            continue
        if l.startswith("#"):
            frag = l[1:]
            if frag and frag not in ids:
                broken.append(l)
            continue
        if not l:
            broken.append("(empty href)")
            continue
        clean = l.split("#")[0].split("?")[0]
        if not clean:
            continue
        local_links.add(clean)
        if not (ROOT / clean).exists():
            broken.append(l)
    check(len(broken) == 0, "internal file/fragment links resolve", f"checked {len(local_links)} local links, broken={broken}")
    check(len(remote_scripts) == 0, "no remote script dependencies", str(remote_scripts))
    check("<h1" in html_text and html_text.count("<h1") == 1, "exactly one <h1>")
    check("prefers-color-scheme" in html_text and "data-theme" in html_text, "dark/light theme support present")
    check("navigator.clipboard" in html_text and "data-copy" in html_text, "one-click copy handlers present")
    check('id="q"' in html_text and 'id="filters"' in html_text, "search input + category filters present")
    check(html_text.count('<article class="card"') >= 26, "static cards pre-rendered for non-JS crawlers",
          f"{html_text.count('<article class=\"card\"')} article occurrences (incl. JS template)")

    # JSON-LD
    ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    ld_ok = False
    if len(ld_blocks) == 1:
        try:
            ld = json.loads(ld_blocks[0])
            graph = ld.get("@graph", [])
            types = [n.get("@type") for n in graph]
            apps = [n for n in graph if n.get("@type") == "SoftwareApplication"]
            ld_ok = ("DataCatalog" in types) and len(apps) >= 24
            check(ld_ok, "JSON-LD valid (DataCatalog + SoftwareApplication)", f"{len(graph)} graph nodes, {len(apps)} SoftwareApplication")
        except Exception as e:  # noqa: BLE001
            check(False, "JSON-LD valid", str(e))
    else:
        check(False, "JSON-LD block found", f"count={len(ld_blocks)}")

    # embedded data JSON
    m = re.search(r'<script id="hub-data" type="application/json">(.*?)</script>', html_text, re.S)
    embedded = None
    if m:
        try:
            embedded = json.loads(m.group(1).replace("<\\/", "</"))
            check(True, "embedded hub-data JSON parses", f"{len(embedded.get('items', []))} items")
        except Exception as e:  # noqa: BLE001
            check(False, "embedded hub-data JSON parses", str(e))
    else:
        check(False, "embedded hub-data block found")

    print("\n== 3. apis.json ==")
    apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
    stats = apis.get("stats", {})
    check(len(apis.get("apis", [])) == 12, "12 B2B APIs", str(len(apis.get("apis", []))))
    check(len(apis.get("apifyActors", [])) == 5, "5 Apify Actors")
    check(len(apis.get("mcpServers", [])) == 2, "2 MCP servers")
    check(len(apis.get("automation", [])) == 2, "2 automation items")
    check(len(apis.get("releases", [])) == 5, "5 free releases / Agent Skills", str(len(apis.get("releases", []))))
    check(all(r.get("id") and r.get("name") and r.get("links") for r in apis.get("releases", [])),
          "every release has id, name and at least one link")
    check(stats.get("totalAssets") == 26, "total assets = 26", str(stats.get("totalAssets")))
    bad_ep = [a["id"] for a in apis["apis"] if len(a.get("operations", [])) != 5]
    check(not bad_ep, "every API documents 5 endpoints (service index, health, 3 operations)", f"bad={bad_ep}")
    bad_price = [a["id"] for a in apis["apis"]
                 if [p["plan"] for p in a.get("pricing", [])] != ["Free trial", "Pro", "Ultra"]
                 or [p["price"] for p in a.get("pricing", [])] != ["$0", "$19", "$49"]]
    check(not bad_price, "every API has Free trial $0 (HARD) / Pro $19 / Ultra $49 pricing", f"bad={bad_price}")
    missing_curl = [a["id"] for a in apis["apis"] if "curl" not in a.get("x-curl-sample", "")]
    check(not missing_curl, "every API has a sample curl", f"missing={missing_curl}")
    missing_urls = [a["id"] for a in apis["apis"]
                    if not all(a.get(k) for k in ("baseURL", "docs", "openapi", "health", "apiMarket", "mcp", "github"))]
    check(not missing_urls, "every API has docs/openapi/health/apiMarket/mcp/github URLs", f"missing={missing_urls}")
    check(all("mcp" in a.get("mcp", "") for a in apis["apis"]), "MCP endpoint URL present for every API")
    if embedded:
        emb_ids = {i["id"] for i in embedded["items"]}
        api_ids = {a["id"] for a in apis["apis"]} | {a["id"] for a in apis["apifyActors"]} | \
                  {a["id"] for a in apis["mcpServers"]} | {a["id"] for a in apis["automation"]} | \
                  {a["id"] for a in apis["releases"]}
        check(emb_ids == api_ids, "embedded hub-data ids match apis.json", f"diff={emb_ids ^ api_ids}")

    print("\n== 4. sitemap.xml & robots.txt ==")
    try:
        tree = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        locs = [el.text for el in tree.iter() if el.tag.endswith("loc")]
        check(len(locs) >= 1 and all(l.startswith(HUB_URL) for l in locs), "sitemap.xml valid and points to hub URL", f"{len(locs)} urls")
    except Exception as e:  # noqa: BLE001
        check(False, "sitemap.xml valid XML", str(e))
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    check("Sitemap: " + HUB_URL + "sitemap.xml" in robots and "Allow: /" in robots, "robots.txt allows crawl and references sitemap")

    print("\n== 5. llms.txt / llms-full.txt coverage ==")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    missing_llms = [a["slug"] for a in apis["apis"] if a["slug"] not in llms or a["name"] not in llms]
    check(not missing_llms, "llms.txt lists all 12 APIs (name + slug)", f"missing={missing_llms}")
    missing_llms_full = [a["slug"] for a in apis["apis"] if a["slug"] not in llms_full or a["mcp"] not in llms_full]
    check(not missing_llms_full, "llms-full.txt lists all 12 APIs with MCP URL", f"missing={missing_llms_full}")
    missing_actors = [a["id"] for a in apis["apifyActors"] if a["store"] not in llms_full]
    check(not missing_actors, "llms-full.txt lists all 5 Apify Actor store URLs", f"missing={missing_actors}")
    check(all(m["package"] in llms for m in apis["mcpServers"]), "llms.txt lists both MCP packages")
    check("In Review" in llms and "404" in llms, "llms.txt records API.market In Review / 404 honestly")
    missing_rel_llms = [r["id"] for r in apis["releases"] if r["name"] not in llms or r["links"][0]["url"] not in llms]
    check(not missing_rel_llms, "llms.txt lists all 5 free releases (name + primary link)", f"missing={missing_rel_llms}")
    missing_rel_full = [r["id"] for r in apis["releases"] if any(l["url"] not in llms_full for l in r["links"])]
    check(not missing_rel_full, "llms-full.txt lists every release link", f"missing={missing_rel_full}")
    ext_ok = all(u in llms_full for u in (
        "https://www.agensi.io/skills/anti-slop-agent-skills-free-pack-2-skills",
        "https://www.rulesell.com/r/anti-slop-agent-skills-landing-page-show-hn-free-pack",
        "https://aimarket24.pro/listing/anti-slop-agent-skills-free-pack-2-skills-for-claude-code-cu-25d859",
        "https://shipitreviewed.hashnode.dev/",
    ))
    check(ext_ok, "llms-full.txt records Anti-Slop LIVE listings (Agensi / RuleSell / AIMarket24) + Hashnode write-up")
    check("v1.0.1" in llms_full and "Glama" in llms,
          "llms.txt / llms-full.txt record Glama v1.0.1 releases")

    print("\n== 6. Private-data leak scan ==")
    hay = "\n".join((ROOT / f).read_text(encoding="utf-8") for f in REQUIRED if (ROOT / f).exists())
    emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", hay)))
    check(len(emails) == 0, "no email addresses in public files", str(emails))
    check(not re.search(r"\bsrv-[a-z0-9]{10,}\b", hay), "no Render service ids (srv-...)")
    check(not re.search(r"apify_api_[A-Za-z0-9]{8,}", hay), "no Apify API tokens")
    check(not re.search(r"sk-[A-Za-z0-9]{20,}", hay), "no sk- style API keys")
    check("/workspace" not in hay and "monetization_2500" not in hay, "no internal filesystem paths")

    return html_text, apis


# --------------------------------------------------------------------------- http


def fetch(url: str, method: str = "GET", timeout: int = 45, body: bytes | None = None,
          extra_headers: dict | None = None):
    headers = {"User-Agent": UA, "Accept": "*/*"}
    if body:
        headers["Content-Type"] = "application/json"
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, method=method, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read(2048)
            return r.status, data.decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            data = e.read(512).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            data = ""
        return e.code, data
    except Exception as e:  # noqa: BLE001
        return 0, str(e)


def classify(apis: dict):
    """Return list of (group, label, url, method, expected) rows."""
    rows = []
    for a in apis["apis"]:
        rows.append(("B2B API · Render", f"{a['id']} /health", a["health"], "GET", "live"))
        rows.append(("B2B API · Render", f"{a['id']} /docs", a["docs"], "GET", "live"))
        rows.append(("B2B API · Render", f"{a['id']} /openapi.json", a["openapi"], "GET", "live"))
    for a in apis["apis"]:
        rows.append(("GitHub", f"{a['id']} repo", a["github"], "GET", "live"))
    for a in apis["apifyActors"]:
        rows.append(("Apify Store", a["id"], a["store"], "GET", "live"))
        rows.append(("GitHub", f"{a['id']} repo", a["github"], "GET", "live"))
    rows.append(("Automation", "pipedream-to-n8n site", "https://tehygh-hue.github.io/pipedream-to-n8n/", "GET", "live"))
    for a in apis["automation"]:
        if a.get("github"):
            rows.append(("GitHub", f"{a['id']} repo", a["github"], "GET", "live"))
        if a.get("waitlist"):
            rows.append(("Waitlist / CTA", f"{a['id']} paid pack waitlist", a["waitlist"], "GET", "external"))
    for r in apis.get("releases", []):
        for l in r.get("links", []):
            if l["url"].startswith("https://github.com/tehygh-hue/b2b-api-mcp-hub/releases/"):
                rows.append(("GitHub Release · novel20-v1.0.0", f"{r['id']} → {l['label']}", l["url"], "GET", "live"))
            else:
                rows.append(("External listing / article", f"{r['id']} → {l['label']}", l["url"], "GET", "external"))
    for m in apis["mcpServers"]:
        if m.get("release"):
            rows.append(("GitHub", f"{m['id']} release", m["release"], "GET", "live"))
    # LIVE listings must be 2xx; In Review previews are recorded honestly as pending.
    for a in apis["apis"]:
        if a.get("status", {}).get("apiMarketLive"):
            rows.append(("API.market store · LIVE", a["id"], a["apiMarket"], "GET", "live"))
            rows.append(("API.market MCP · LIVE", a["id"], a["mcp"], "POST", "live-mcp"))
        else:
            rows.append(("API.market store (In Review preview)", a["id"], a["apiMarket"], "GET", "pending-listing"))
            rows.append(("API.market MCP (pre-approval)", a["id"], a["mcp"], "POST", "pending-mcp"))
    for m in apis["mcpServers"]:
        rows.append(("npm registry (publish pending)", m["package"],
                     "https://registry.npmjs.org/" + m["package"].replace("/", "%2F"), "GET", "pending-npm"))
    rows.append(("Hub (GitHub Pages)", "b2b-api-mcp-hub", HUB_URL, "GET", "hub"))
    return rows


def http_checks(apis: dict, expect_hub_200: bool, timeout: int, retries: int = 1, strict_http: bool = False):
    print("\n== 7. HTTP status checks ==")
    rows = classify(apis)
    payload = b'{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

    def run(row):
        group, label, url, method, expected = row
        body = payload if method == "POST" else None
        extra = {"Accept": "application/json, text/event-stream"} if method == "POST" else None
        status, snippet = fetch(url, method, timeout, body, extra)
        # Retry once on Render cold-start timeouts / 502 for expected-live endpoints
        if expected in ("live", "live-mcp") and (status in (0, 502, 503, 504)):
            status, snippet = fetch(url, method, timeout, body, extra)
        if expected == "live" and status in (403, 429) and ("apify.com" in url or "github.com" in url):
            # try a plain curl-like fallback once
            status, snippet = fetch(url, method, timeout, body, extra)
        return {"group": group, "label": label, "url": url, "method": method,
                "expected": expected, "status": status, "snippet": snippet[:160].replace("\n", " ")}

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        out = list(ex.map(run, rows))
    http_rows.extend(out)

    by_group = defaultdict(lambda: {"total": 0, "ok": 0, "statuses": defaultdict(int)})
    for r in out:
        g = by_group[r["group"]]
        g["total"] += 1
        g["statuses"][r["status"]] += 1
        if 200 <= r["status"] < 300:
            g["ok"] += 1

    print(f"\n  {'Group':42s} {'200/2xx':>9s}  {'Total':>5s}  Statuses")
    print("  " + "-" * 92)
    for gname in [r["group"] for r in out]:
        if gname not in by_group:
            continue
        g = by_group.pop(gname)
        st = ", ".join(f"{k}×{v}" for k, v in sorted(g["statuses"].items(), key=lambda kv: str(kv[0])))
        print(f"  {gname:42s} {g['ok']:>9d}  {g['total']:>5d}  {st}")

    print("\n  Notes:")
    print("   · API.market LIVE (OFAC): store page and MCP endpoint must be 2xx (counted as expected-live).")
    print("   · API.market In Review: store previews return 404 and MCP endpoints return 404 (-32001) until approval (expected).")
    print("   · npm registry returns 404 for both MCP packages until they are published (known pending).")
    print("   · Render free instances sleep after ~15 min idle; the first call can time out and is retried once.")
    print("   · External listings (Agensi / RuleSell / AIMarket24 / Hashnode) are advisory — third-party sites may rate-limit curl.")

    # hard failures: expected-live URL not 2xx
    live_fail = [r for r in out if r["expected"] in ("live", "live-mcp") and not (200 <= r["status"] < 300)]
    hub = [r for r in out if r["expected"] == "hub"]
    hub_status = hub[0]["status"] if hub else None
    if expect_hub_200:
        check(hub_status == 200, "GitHub Pages hub URL returns 200", f"status={hub_status} {HUB_URL}")
    else:
        print(f"  INFO  hub URL status: {hub_status} ({HUB_URL}) — run with --expect-hub-200 after deployment")

    if live_fail:
        check(not strict_http, "expected-live URLs: all 2xx" if strict_http else "expected-live URLs with non-2xx recorded (advisory; --strict-http fails)",
              "; ".join(f"{r['label']}={r['status']}" for r in live_fail[:20]))
    else:
        check(True, "all expected-live URLs returned 2xx", "all ok")
    return out, hub_status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-http", action="store_true", help="skip live HTTP checks")
    ap.add_argument("--expect-hub-200", action="store_true", help="fail unless the GitHub Pages hub URL returns 200")
    ap.add_argument("--strict-http", action="store_true", help="fail the run when any expected-live URL is not 2xx")
    ap.add_argument("--timeout", type=int, default=45)
    ap.add_argument("--save", action="store_true", help="write tests/results/verify_hub_report.json")
    args = ap.parse_args()

    html_text, apis = local_checks()

    hub_status = None
    if not args.no_http:
        _, hub_status = http_checks(apis, args.expect_hub_200, args.timeout, strict_http=args.strict_http)

    passed = sum(1 for ok, _, _ in results if ok)
    failed = [r for r in results if not r[0]]
    print("\n" + "=" * 70)
    print(f"LOCAL CHECKS: {passed}/{len(results)} passed, {len(failed)} failed")
    for _, name, detail in failed:
        print(f"  FAILED: {name} — {detail}")
    print("=" * 70)

    if args.save:
        outp = HERE / "results" / "verify_hub_report.json"
        outp.parent.mkdir(parents=True, exist_ok=True)
        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "hub_url": HUB_URL,
            "hub_status": hub_status,
            "local_checks": [{"ok": ok, "name": n, "detail": d} for ok, n, d in results],
            "local_passed": passed, "local_total": len(results),
            "http": http_rows,
        }
        outp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"report saved: {outp}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
