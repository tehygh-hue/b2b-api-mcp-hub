#!/usr/bin/env python3
"""Build the 5 Free Creator Packs landing pages under `free-packs/`.

Outputs:
  free-packs/index.html
  free-packs/<slug>/index.html  (x5)
  free-packs/free-packs.json

The pages are static, dependency-free, and contain no ad code and no personal
data. They link to the 5 ZIPs attached to the GitHub Release `free-packs-v1.0.0`
of tehygh-hue/b2b-api-mcp-hub and carry CTAs to the two LIVE API.market
pay-as-you-go APIs plus a plain cross-link to kr-fiscal-check.dynv6.net.

Standard library only. Run from anywhere: python3 scripts/build_free_packs.py
"""
from __future__ import annotations

import html
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent                      # .../b2b-api-mcp-hub
SITE = "https://tehygh-hue.github.io/b2b-api-mcp-hub/"
HUB = SITE
FREE = SITE + "free-packs/"
REPO = "https://github.com/tehygh-hue/b2b-api-mcp-hub"
RELEASE_TAG = "free-packs-v1.0.0"
RELEASE_URL = f"{REPO}/releases/tag/{RELEASE_TAG}"
RELEASE_DL = f"{REPO}/releases/download/{RELEASE_TAG}"
UPDATED = "2026-12-29"

OFAC_URL = "https://api.market/store/workflowrefugee/ofac-sanctions-screening"
WF_URL = "https://api.market/store/workflowrefugee/workflow-refugee-audit"
FISCAL_URL = "https://kr-fiscal-check.dynv6.net/"

PACKS = [
    {
        "slug": "svg-icons",
        "file": "clean_svg_icon_pack_v1.zip",
        "size": "251 KB",
        "size_bytes": 251035,
        "sha256": "54b500f4adb9bd47946880135b70d1302a967aa36f3cc4986241a92cfe2506df",
        "img": "svg-icon-badge-pack.png",
        "img_alt": "Clean SVG Icon & Badge Pack cover — 40 line icons and 40 round e-commerce badges",
        "page_title": "Clean SVG Icon & Badge Pack — 80 E-commerce & SaaS Icons (Free SVG Download)",
        "card_title": "Clean SVG Icon & Badge Pack",
        "h1": "Clean SVG Icon & Badge Pack",
        "tagline": "40 line icons + 40 matching round badges for storefronts, SaaS dashboards and landing pages — 24×24 grid, 1.8 px stroke, plain editable SVG.",
        "card_blurb": "40 line icons + 40 round badges for e-commerce and SaaS stores — 24×24 grid, 1.8 px stroke, editable SVG.",
        "badges": ["SVG", "40 icons + 40 badges", "251 KB"],
        "facts": ["80 SVG files", "24×24 grid · 1.8 px stroke", "No rasters, fonts or scripts", "Commercial license"],
        "what_inside": [
            "<code>icons/</code> — 40 line icons (.svg), <code>viewBox=\"0 0 24 24\"</code>, stroke <code>#1F2937</code>, 1.8 px, round caps and joins",
            "<code>badges/</code> — 40 round 64×64 badges (.svg), white glyph on a dark circle (<code>#111827</code>)",
            "<code>preview_sheet.png</code> — catalog preview of every icon and badge (1014×1406 px)",
            "<code>icon_index.csv</code> — slug → label → category → file path",
            "<code>README.txt</code> + <code>LICENSE.txt</code>",
        ],
        "categories": [
            ("Trust", 5, "badge_verified, badge_trust, badge_authentic, badge_guarantee, badge_award"),
            ("Shipping", 5, "shipping_truck, shipping_box, shipping_fast, shipping_tracking, shipping_package_check"),
            ("Returns", 4, "return_arrow, free_returns, exchange, refund_money"),
            ("Security", 5, "lock_secure, shield_lock, privacy_eye_off, encrypted_key, ssl_certificate"),
            ("Sale", 5, "discount_tag, megaphone, gift, sale_percent_badge, coupon_ticket"),
            ("AI", 5, "ai_sparkle, chat_ai, robot, magic_wand, cpu_chip"),
            ("Payment", 6, "credit_card, wallet, secure_payment, payment_bank, payment_coin, payment_mobile"),
            ("Reviews", 5, "star_rating, five_star, thumbs_up, review_chat, rating_bars"),
        ],
        "how_to": [
            "Inline SVG: paste the icon markup straight into HTML and change the stroke color (or replace <code>stroke=\"#1F2937\"</code> with <code>stroke=\"currentColor\"</code> to inherit CSS color).",
            "Static use: <code>&lt;img src=&quot;icons/shipping_truck.svg&quot; width=&quot;24&quot; height=&quot;24&quot; alt=&quot;&quot;&gt;</code>.",
            "Figma / Illustrator / Sketch: drag-and-drop the .svg files.",
            "Recommended display sizes: icons 16 / 20 / 24 / 32 px, badges 48 / 64 px.",
        ],
        "license": "Standard commercial license — unlimited personal and commercial projects, no attribution required. You may not resell or redistribute the SVG source files themselves as an icon pack. All shapes are original geometry (24×24 grid, 1.8 px stroke).",
        "verified": "80 SVG files · XML/metadata checks pass · no embedded rasters · 80/80 render checked · ZIP CRC pass",
        "keywords": "svg icons, icon pack, ecommerce icons, saas icons, trust badges, line icons, free svg, shopify icons",
    },
    {
        "slug": "low-poly-desk-props",
        "file": "lowpoly_desk_props_pack_v1.zip",
        "size": "513 KB",
        "size_bytes": 513435,
        "sha256": "52ad78420b373171ca94684839c01e3d5c1be03823d313d7084d0a76d76fcdb5",
        "img": "low-poly-desk-props.png",
        "img_alt": "Low-Poly Desk Props pack cover — 10 flat-shaded desk and office 3D models",
        "page_title": "Low-Poly Desk Props — 10 Game-Ready 3D Models (Free OBJ + MTL + GLB Download)",
        "card_title": "Low-Poly Desk Props — 10 Game-Ready Models",
        "h1": "Low-Poly Desk Props",
        "tagline": "10 original low-poly desk and office props in one consistent flat-shaded style — 2,456 triangles total, watertight-verified, OBJ+MTL and GLB.",
        "card_blurb": "10 watertight low-poly desk props in OBJ+MTL and GLB — 2,456 triangles, PBR materials, real-world meters.",
        "badges": ["OBJ + MTL", "GLB", "10 models", "513 KB"],
        "facts": ["10 models · 2,456 triangles", "OBJ+MTL and glTF 2.0 GLB", "Watertight 10/10", "Royalty-free commercial"],
        "what_inside": [
            "10 × GLB (glTF 2.0 binary, PBR metallic-roughness, emissive on screens) and 10 × OBJ with MTL — <code>models/01_mini_desk</code> … <code>models/10_keyboard</code>",
            "Models: mini desk · coffee mug &amp; saucer · laptop · book stack · potted plant · stand lamp · desk chair · monitor · bookshelf speaker · mechanical keyboard",
            "<code>preview_3d_sheet.png</code> — isometric contact sheet of all 10 models",
            "<code>manifest.json</code> — per-model triangle/vertex counts, bounds, materials, topology checks",
            "<code>README.md</code> · <code>LICENSE.txt</code>",
        ],
        "categories": None,
        "how_to": [
            "<strong>Blender:</strong> File → Import → Wavefront (.obj) or glTF 2.0 (.glb); the MTL is loaded automatically for OBJ.",
            "<strong>Unity / Unreal / Godot / Three.js / Babylon.js:</strong> drop the <code>.glb</code> in — materials included.",
            "Real-world scale in metres, Y-up, origin on the ground (min Y = 0). No textures needed — colour comes from material factors, so the whole pack is about 0.5 MB.",
            "Enable flat shading where your engine supports it; material names are semantic (<code>wood_oak</code>, <code>metal_gray</code>, <code>screen_blue</code>, …).",
        ],
        "license": "Royalty-free commercial license — use the models in personal, commercial and client projects, modify and combine them freely. You may not resell or redistribute the source model files as a 3D asset pack or free download, or use them to train generative AI that reproduces the assets.",
        "verified": "10 models · 2,456 triangles · 128 closed components · watertight 10/10 · winding 10/10 · 0 non-manifold edges · 0 degenerate faces · OBJ↔GLB parity 10/10",
        "keywords": "low poly 3d models, desk props, game assets, glb, obj, blender, unity, godot, unreal, free 3d models",
    },
    {
        "slug": "jlpt-anki",
        "file": "JLPT_N2_N1_200_Anki_Deck_v1.zip",
        "size": "31 KB",
        "size_bytes": 30807,
        "sha256": "4f308e3110134371be42f9548a90d99da1341ce31bd3292f0521531b228d7403",
        "img": "jlpt-n2-n1-anki.png",
        "img_alt": "JLPT N2/N1 200 Anki flashcards deck cover",
        "page_title": "JLPT N2/N1 200 — Vocabulary & Grammar Anki Flashcards (Free .apkg Download)",
        "card_title": "JLPT N2/N1 200 — Anki Flashcards",
        "h1": "JLPT N2/N1 200 — Vocabulary &amp; Grammar Anki Deck",
        "tagline": "200 JLPT N2/N1 flashcards — vocabulary and grammar with kana readings, English meanings and natural example sentences. Ready-to-import Anki .apkg.",
        "card_blurb": "200 JLPT N2/N1 vocabulary & grammar cards with kana, English meanings and example sentences. Ready-to-import .apkg.",
        "badges": ["Anki .apkg", "200 cards", "N2 + N1", "31 KB"],
        "facts": ["200 notes · 200 cards", "125 N2 / 75 N1", "8 fields per card", "Night-mode template"],
        "what_inside": [
            "<code>anki_jlpt_n2_n1_200.apkg</code> — 200 notes · 200 cards · 8 fields per card (Anki Desktop, AnkiDroid, AnkiMobile, AnkiWeb sync)",
            "Breakdown: N2 vocabulary 100 · N1 vocabulary 50 · N2 grammar 25 · N1 grammar 25",
            "Card fields: Expression · Reading (kana) · English meaning · Part of speech · Level · Example (Japanese) · Example (English) · Note (collocation / synonym / contrast)",
            "Grammar set includes 〜わけにはいかない、〜ざるを得ない、〜かねない、〜がち、〜つつある、〜をめぐって and more",
            "<code>README.txt</code> — import steps and licence",
        ],
        "categories": None,
        "how_to": [
            "Save the .apkg file, then open <strong>Anki → File → Import</strong> and pick <code>anki_jlpt_n2_n1_200.apkg</code>.",
            "On AnkiDroid tap the downloaded file; on AnkiMobile use Share → Open in Anki.",
            "Sync with AnkiWeb if you want the deck on every device.",
        ],
        "license": "Personal, single-user license — no resale, redistribution or reposting of the .apkg file or card text. Content was written for this product; no copied textbook or copyrighted material. Anki is a trademark of its owner; not affiliated with or endorsed by Anki.",
        "verified": "200 notes · 200 cards · 8 fields per card · kana readings and English examples on every card · ZIP CRC pass",
        "keywords": "jlpt, anki, jlpt n2, jlpt n1, japanese vocabulary, japanese grammar, flashcards, apkg, free anki deck",
    },
    {
        "slug": "small-business-spreadsheets",
        "file": "Excel_SmallBusiness_Templates_2027_v1.zip",
        "size": "49 KB",
        "size_bytes": 49343,
        "sha256": "83eee180f0eccb1f3778ef2446b6faa4230c77ffe3d87b2a9e31598b707c0972",
        "img": "small-business-spreadsheets.png",
        "img_alt": "Small-Business Spreadsheet Templates 2027 cover — rental cashflow and ecommerce profit workbooks",
        "page_title": "Small-Business Spreadsheet Templates 2027 — Rental Cashflow + Ecommerce Profit (Free Excel / Google Sheets)",
        "card_title": "Small-Business Spreadsheet Templates 2027",
        "h1": "Small-Business Spreadsheet Templates 2027",
        "tagline": "Two live-formula Excel / Google Sheets workbooks for small-business owners — rental property cashflow and ecommerce margin + inventory. 960 formulas, 9 charts, no macros.",
        "card_blurb": "Two live-formula workbooks — US rental property cashflow + ecommerce profit & inventory. 960 formulas, 9 charts, no macros.",
        "badges": ["Excel", "Google Sheets", "2 workbooks", "49 KB"],
        "facts": ["960 formulas · 9 charts", "16 sheets across 2 workbooks", "No macros or add-ins", "Sample deals included"],
        "what_inside": [
            "<strong>US_Rental_Property_Cashflow_2027.xlsx</strong> — 8 sheets · 431 formulas · 5 charts: monthly P&amp;I, 12-month cash flow (vacancy, management, tax, insurance, HOA, maintenance, CapEx, utilities…), amortization schedule, Cap Rate, Cash-on-Cash, DSCR, GRM, expense ratio, break-even occupancy, 27.5-year depreciation, after-tax cash flow and a dashboard with 8 KPI cards and conditional flags. Sample deal: $245,000 · 30% down · 6.25% · 30 yr → NOI $16,064 · CFBT +$3,393/yr · Cap 6.12% · DSCR 1.27x.",
            "<strong>Ecommerce_Profit_Margin_Inventory_2027.xlsx</strong> — 8 sheets · 529 formulas · 4 charts: per-unit net profit, margin, ROI, break-even price, 30-day revenue/profit, BELOW TARGET flags, reorder point and REORDER NOW / LOW STOCK status, suggested order quantity and cash needed, 12-month P&amp;L projection. Sample data: 12 SKUs · 30-day revenue $34,558 · net profit $5,062 · blended margin 14.6% · 7 reorders flagged.",
            "<code>README.txt</code> — how to open, edit and recalculate",
        ],
        "categories": None,
        "how_to": [
            "Open in Microsoft Excel 2016+ (recommended), Google Sheets (File → Import → Upload) or LibreOffice Calc (charts may render slightly differently in Google Sheets).",
            "Edit only the blue input cells — every sheet, KPI card and chart recalculates.",
            "Each workbook has a README tab with assumptions and a sample deal / sample SKUs.",
        ],
        "license": "Personal or single-business license — no resale, redistribution or reposting. Sample numbers are fictional and for illustration only; this is not tax, legal, accounting or investment advice.",
        "verified": "431 + 529 = 960 formulas · recalculation errors 0 · 9 charts · 16 sheets · sample deal and 12-SKU demo included",
        "keywords": "excel templates, google sheets, rental property cashflow, airbnb spreadsheet, ecommerce profit margin, inventory tracker, small business spreadsheet, free template",
    },
    {
        "slug": "cinema-lut-pack",
        "file": "Cinema_LUT_Pack_10_Original_3D_LUTs.zip",
        "size": "20.2 MB",
        "size_bytes": 20204535,
        "sha256": "fe618df5145468ddd1854be1b475ced7e77f3b850bdad0846a0f9db8e50cf51f",
        "img": "cinema-lut-pack.png",
        "img_alt": "Cinema LUT Pack cover — 10 original 3D color-grading LUTs",
        "page_title": "Cinema LUT Pack — 10 Original 3D LUTs for DaVinci Resolve, Premiere, FCP, AE, OBS (Free .cube Download)",
        "card_title": "Cinema LUT Pack — 10 Original 3D LUTs",
        "h1": "Cinema LUT Pack — 10 Original 3D LUTs",
        "tagline": "10 original procedurally generated 3D LUTs (.cube, 33×33×33) — drop one on your footage and get a finished look in one click.",
        "card_blurb": "10 procedurally generated .cube 3D LUTs (33×33×33) for Resolve, Premiere, FCP, AE, OBS — with before/after contact sheets.",
        "badges": [".cube", "33×33×33", "10 LUTs", "20.2 MB"],
        "facts": ["10 × 35,937-entry .cube files", "Rec.709 / sRGB", "Before/after + 24-patch charts", "Royalty-free commercial"],
        "what_inside": [
            "<code>cube/01_Teal_Orange_Cinema.cube</code> — teal shadows, warm orange skin &amp; highlights (trailers, interviews, travel)",
            "<code>cube/02_Warm_Analog_Film.cube</code> — faded warm 35mm feel, lifted blacks (weddings, vlogs)",
            "<code>cube/03_Moody_Rainy_Seoul.cube</code> — cold, desaturated blue-cyan overcast (rain city b-roll, thriller)",
            "<code>cube/04_Crisp_SaaS_Clean.cube</code> — bright, clean, slightly cool whites (product demos, SaaS promos)",
            "<code>cube/05_Vintage_Kodak.cube</code> — golden consumer-film warmth, cyan shadows (retro montages, summer travel)",
            "<code>cube/06_Desaturated_Noir.cube</code> — near-monochrome silver look, cool steel tint (crime, dramatic portraits)",
            "<code>cube/07_Golden_Hour.cube</code> — sun-drenched amber glow (sunset reels, outdoor lifestyle)",
            "<code>cube/08_Matte_Editorial.cube</code> — lifted matte blacks, muted palette (minimal brand films, lookbooks)",
            "<code>cube/09_Cyberpunk_Neon.cube</code> — magenta shadows, electric cyan highlights (night city, gaming, music videos)",
            "<code>cube/10_Documentary_Neutral.cube</code> — faithful neutral base grade (documentary, interviews, news)",
            "<code>previews/</code> — before/after comparison sheets, contact sheets and a 24-patch colour/skin-tone chart rendered with each LUT",
            "<code>README.txt</code> — install guide for every supported app",
        ],
        "categories": None,
        "how_to": [
            "<strong>DaVinci Resolve (17/18/19):</strong> Project Settings → Color Management → Open LUT Folder → copy the .cube files → Update Lists → pick the LUT on the Color page.",
            "<strong>Premiere Pro:</strong> Lumetri Color → Creative → Look → Browse… → select the .cube (adjust Intensity to taste).",
            "<strong>After Effects / Photoshop:</strong> Lumetri Color or Color Lookup → Load 3D LUT. <strong>Final Cut Pro:</strong> copy to ~/Movies/Motion Templates/LUTs then choose Custom LUT.",
            "<strong>OBS:</strong> add a LUT filter on the source and select the file. <strong>CapCut desktop:</strong> Adjust → LUT → Import.",
            "LUTs are designed for Rec.709 / sRGB SDR footage exposed normally. For LOG footage, convert to Rec.709 with the camera's official conversion LUT first.",
        ],
        "license": "Royalty-free commercial license — use in client work, YouTube, ads, films, unlimited projects. Every LUT was generated from original colour-science code; no third-party LUT data. You may not resell the raw .cube files as a LUT pack.",
        "verified": "10 LUTs × 33×33×33 = 35,937 entries each · minimum pairwise RMS 0.0328 · minimum RMS vs original 0.0295 · previews rendered from synthetic test scenes",
        "keywords": "free luts, 3d lut, .cube, color grading, davinci resolve luts, premiere pro luts, final cut pro, obs lut, cinematic luts, teal and orange",
    },
]

API_CARDS = [
    {
        "id": "ofac",
        "name": "US Sanctions &amp; OFAC SDN Screening API",
        "url": OFAC_URL,
        "tag": "LIVE on API.market · PAYG $0.0228/call",
        "blurb": "Fuzzy-screen people, companies, vessels, aircraft and crypto wallets against the official U.S. Treasury OFAC SDN list — 0–100 match score and an instant BLOCK / MANUAL_REVIEW / CLEAR decision. 5 endpoints, MCP-ready.",
        "price": "Free 50 calls / 7 days · Pro $19/mo · Ultra $49/mo · <strong>PAYG $0.0228/call</strong>",
        "cta": "Subscribe on API.market →",
        "docs": "https://ofac-sanctions-screening-api.onrender.com/docs",
    },
    {
        "id": "workflow",
        "name": "Workflow Refugee Converter &amp; Audit API",
        "url": WF_URL,
        "tag": "LIVE on API.market · PAYG $0.0228/call",
        "blurb": "Audit Pipedream workflow exports, score migration risk, and convert them to n8n workflow JSON — with Data Store gap analysis, effort estimates and node mapping diffs. 5 endpoints, MCP-ready.",
        "price": "Free 50 calls / 7 days · <strong>PAYG $0.0228/call</strong>",
        "cta": "Subscribe on API.market →",
        "docs": "https://workflow-refugee-audit-api.onrender.com/docs",
    },
]

CSS = r"""
:root{
  --bg:#0b0f17; --panel:#121826; --panel-2:#182133; --border:#25314a; --text:#e6edf7; --muted:#93a4bd;
  --accent:#5b9dff; --accent-ink:#04122b; --green:#3ddc97; --amber:#ffb454; --chip:#1c2740; --violet:#c792ea;
  --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,"Noto Sans",sans-serif;
}
html[data-theme="light"]{
  --bg:#f4f7fb; --panel:#ffffff; --panel-2:#f0f4fa; --border:#d7e0ee; --text:#111a2b; --muted:#5a6b85;
  --accent:#1f5fd6; --accent-ink:#ffffff; --green:#0f8a5f; --amber:#a56300; --chip:#eaeff8; --violet:#7b3fb0;
}
@media (prefers-color-scheme: light){
  html:not([data-theme]){ --bg:#f4f7fb; --panel:#ffffff; --panel-2:#f0f4fa; --border:#d7e0ee; --text:#111a2b; --muted:#5a6b85; --accent:#1f5fd6; --accent-ink:#ffffff; --green:#0f8a5f; --amber:#a56300; --chip:#eaeff8; --violet:#7b3fb0; }
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--text);font-family:var(--sans);line-height:1.6}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
img{max-width:100%;height:auto;display:block}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--border)}
.top-row{display:flex;align-items:center;gap:14px;padding:12px 0;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:17px;letter-spacing:-.2px;white-space:nowrap;color:var(--text)}
.brand .dot{width:11px;height:11px;border-radius:50%;background:linear-gradient(135deg,var(--accent),var(--green));display:inline-block}
.nav{display:flex;gap:14px;align-items:center;margin-left:auto;flex-wrap:wrap;font-size:13px}
.nav a{color:var(--muted)}
.nav a:hover{color:var(--accent)}
.theme-btn{background:var(--panel-2);color:var(--text);border:1px solid var(--border);border-radius:999px;padding:5px 11px;font-size:12px;cursor:pointer}
.theme-btn:hover{border-color:var(--accent)}
.crumbs{font-size:13px;color:var(--muted);margin:18px 0 2px}
.crumbs a{color:var(--muted)}
.hero{padding:26px 0 14px}
.hero h1{font-size:clamp(27px,4.2vw,42px);line-height:1.14;margin:0 0 10px;letter-spacing:-.8px}
.hero .lead{margin:0 0 16px;color:var(--muted);font-size:16.5px;max-width:820px}
.eyebrow{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--green);background:color-mix(in srgb,var(--green) 12%,transparent);border:1px solid color-mix(in srgb,var(--green) 40%,var(--border));border-radius:999px;padding:3px 10px;margin-bottom:10px}
.stats{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0 4px}
.stat{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:7px 13px;font-size:13px;color:var(--muted)}
.stat b{color:var(--text);font-size:14.5px;margin-right:4px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:18px;padding:12px 0 8px}
.card{background:var(--panel);border:1px solid var(--border);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.card .cover{display:block;background:var(--panel-2);aspect-ratio:1260/1000;overflow:hidden}
.card .cover img{width:100%;height:100%;object-fit:cover}
.card-body{padding:18px 20px 20px;display:flex;flex-direction:column;flex:1}
.badges{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}
.badge{font-size:11.5px;font-weight:650;border-radius:999px;padding:2px 9px;border:1px solid var(--border);color:var(--muted);background:var(--panel-2);white-space:nowrap}
.badge.free{color:var(--green);border-color:color-mix(in srgb,var(--green) 45%,var(--border))}
.badge.type{color:var(--violet);border-color:color-mix(in srgb,var(--violet) 45%,var(--border))}
.card h2{font-size:19px;line-height:1.25;margin:0 0 6px;letter-spacing:-.3px}
.card h2 a{color:var(--text)}
.card p.blurb{margin:0 0 10px;color:var(--muted);font-size:14px}
.facts{list-style:none;margin:0 0 14px;padding:0;font-size:13px;color:var(--muted)}
.facts li{padding-left:18px;position:relative;margin:3px 0}
.facts li::before{content:"✓";position:absolute;left:0;color:var(--green);font-weight:700}
.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:auto}
.btn{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;border-radius:9px;padding:8px 13px;border:1px solid var(--border);background:var(--panel-2);color:var(--text);text-decoration:none}
.btn:hover{border-color:var(--accent);text-decoration:none}
.btn.primary{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.btn.primary:hover{filter:brightness(1.08)}
.btn.big{font-size:15px;padding:11px 18px;border-radius:11px}
.btn.ghost{background:transparent;color:var(--muted)}
.section-title{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:26px 0 8px;font-weight:700}
.pack-hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:26px;align-items:start;padding:10px 0 8px}
.pack-hero .cover{border:1px solid var(--border);border-radius:16px;overflow:hidden;background:var(--panel-2)}
.pack-hero p.tagline{font-size:17px;margin:0 0 14px;color:var(--text)}
.meta-table{width:100%;border-collapse:collapse;font-size:13.5px;margin:14px 0 0}
.meta-table td{padding:7px 8px;border-top:1px solid var(--border);vertical-align:top;color:var(--muted)}
.meta-table td:first-child{width:34%;color:var(--text);font-weight:600}
.meta-table code{font-family:var(--mono);font-size:12.5px;color:var(--text);word-break:break-all}
.panel{background:var(--panel);border:1px solid var(--border);border-radius:16px;padding:18px 20px;margin:16px 0}
.panel h2{font-size:18px;margin:0 0 8px;letter-spacing:-.2px}
.panel h3{font-size:14.5px;margin:14px 0 6px}
.panel ul,.panel ol{margin:0;padding-left:20px;color:var(--muted);font-size:14px}
.panel li{margin:5px 0}
.panel code{font-family:var(--mono);font-size:12.5px;color:var(--text);background:var(--chip);border-radius:5px;padding:1px 5px}
.cat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:8px;margin-top:8px}
.cat{background:var(--panel-2);border:1px solid var(--border);border-radius:10px;padding:8px 11px;font-size:12.5px;color:var(--muted)}
.cat b{color:var(--text)}
.preview-img{border:1px solid var(--border);border-radius:12px;margin-top:12px;background:var(--panel-2)}
.api-band{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px;margin:14px 0 6px}
.api-card{background:linear-gradient(135deg,color-mix(in srgb,var(--green) 10%,var(--panel)),var(--panel));border:1px solid color-mix(in srgb,var(--green) 45%,var(--border));border-radius:16px;padding:16px 18px;display:flex;flex-direction:column}
.api-card h3{font-size:16.5px;margin:0 0 6px;line-height:1.3}
.api-card p{font-size:13px;color:var(--muted);margin:0 0 8px}
.api-card .price{font-size:12.5px;color:var(--text);margin:0 0 10px}
.api-card .actions{margin-top:auto}
.network{display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between;background:var(--panel);border:1px dashed var(--border);border-radius:14px;padding:14px 18px;margin:18px 0 8px}
.network p{margin:0;font-size:13.5px;color:var(--muted)}
.network .actions{margin:0}
footer{border-top:1px solid var(--border);padding:20px 0 40px;color:var(--muted);font-size:12.5px;margin-top:20px}
footer p{margin:6px 0}
.kv{font-family:var(--mono);font-size:12px;color:var(--muted)}
@media (max-width:760px){
  .pack-hero{grid-template-columns:1fr}
  .nav{gap:10px}
  .card-body{padding:16px}
}
"""

THEME_JS = r"""
(function(){
  try{
    var root=document.documentElement, btn=document.getElementById("themeBtn");
    var saved=null; try{ saved=localStorage.getItem("fp-theme"); }catch(e){}
    if(saved){ root.setAttribute("data-theme", saved); }
    if(btn){ btn.addEventListener("click", function(){
      var cur=root.getAttribute("data-theme");
      var prefersLight=window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches;
      var isLight = cur ? cur==="light" : prefersLight;
      var next = isLight ? "dark" : "light";
      root.setAttribute("data-theme", next);
      try{ localStorage.setItem("fp-theme", next); }catch(e){}
    }); }
  }catch(e){}
})();
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def header(depth: int) -> str:
    p = "../" * depth
    return f"""<header class="top">
  <div class="wrap top-row">
    <a class="brand" href="{p}free-packs/"><span class="dot" aria-hidden="true"></span>Free Creator Packs</a>
    <nav class="nav" aria-label="Site navigation">
      <a href="{p}free-packs/">All 5 packs</a>
      <a href="{p}">B2B API Hub</a>
      <a href="{OFAC_URL}" rel="noopener" target="_blank">OFAC API · LIVE</a>
      <a href="{WF_URL}" rel="noopener" target="_blank">Workflow API · LIVE</a>
      <a href="{FISCAL_URL}" rel="noopener" target="_blank">Fiscal calculators</a>
      <button class="theme-btn" id="themeBtn" type="button" aria-label="Toggle color theme">☀︎ / ☾</button>
    </nav>
  </div>
</header>"""


def api_band() -> str:
    out = ['<section aria-label="Developer APIs from the same maker">',
           '<h2 class="section-title">Developer tools from the same maker · LIVE on API.market</h2>',
           '<div class="api-band">']
    for a in API_CARDS:
        out.append(f"""  <article class="api-card" id="api-{a['id']}">
    <span class="badge free">{a['tag']}</span>
    <h3>{a['name']}</h3>
    <p>{a['blurb']}</p>
    <p class="price">{a['price']}</p>
    <div class="actions">
      <a class="btn primary" href="{a['url']}" rel="noopener" target="_blank">{a['cta']}</a>
      <a class="btn ghost" href="{a['docs']}" rel="noopener" target="_blank">API docs</a>
    </div>
  </article>""")
    out.append("</div></section>")
    return "\n".join(out)


def network_band() -> str:
    return f"""<section class="network" aria-label="From our network">
  <p><strong>From our network:</strong> free Korean fiscal &amp; tax calculators at <a href="{FISCAL_URL}" rel="noopener" target="_blank">kr-fiscal-check.dynv6.net</a> · the full developer catalog at <a href="{HUB}" rel="noopener">B2B API &amp; MCP Hub</a>.</p>
  <div class="actions">
    <a class="btn" href="{FISCAL_URL}" rel="noopener" target="_blank">Open kr-fiscal-check →</a>
    <a class="btn" href="{HUB}" rel="noopener">Open B2B API Hub →</a>
  </div>
</section>"""


def footer(depth: int) -> str:
    return f"""<footer>
  <p><strong>Free Creator Packs v1.0.0</strong> — 5 original packs, free direct download, no signup and no paywall. Mirrored on <a href="{RELEASE_URL}" rel="noopener" target="_blank">GitHub Release {RELEASE_TAG}</a>.</p>
  <p>Licences are included inside each ZIP. More developer tools: <a href="{HUB}" rel="noopener">B2B API &amp; MCP Hub</a> · <a href="{OFAC_URL}" rel="noopener" target="_blank">OFAC Sanctions Screening API</a> · <a href="{WF_URL}" rel="noopener" target="_blank">Workflow Refugee Converter &amp; Audit API</a> · fiscal calculators at <a href="{FISCAL_URL}" rel="noopener" target="_blank">kr-fiscal-check.dynv6.net</a>.</p>
  <p class="kv">No ads, no trackers, no email signup on this page. Independent products — not affiliated with Anki, Pipedream, n8n, DaVinci Resolve, Adobe, Apple, OBS, Unity, Unreal, Godot, Microsoft or Google.</p>
</footer>"""


def build_index() -> str:
    canonical = FREE
    title = "5 Free Creator Packs — Free Direct Downloads (SVG icons, Low-Poly 3D, JLPT Anki, Excel templates, Cinema LUTs)"
    desc = "Download 5 free creator packs with no signup: 80 SVG e-commerce icons, 10 low-poly 3D desk props, 200 JLPT N2/N1 Anki cards, 2 small-business spreadsheet templates and 10 cinema 3D LUTs. Direct GitHub downloads."
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CollectionPage", "@id": canonical, "url": canonical, "name": title,
             "description": desc, "isPartOf": {"@id": HUB}, "dateModified": UPDATED},
            {"@type": "ItemList", "name": "5 Free Creator Packs", "numberOfItems": len(PACKS),
             "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "url": f"{FREE}{p['slug']}/", "name": p["h1"]}
                 for i, p in enumerate(PACKS)
             ]},
        ],
    }
    cards = []
    for p in PACKS:
        dl = f"{RELEASE_DL}/{p['file']}"
        badges = '<span class="badge free">Free · $0</span>' + "".join(f'<span class="badge">{esc(b)}</span>' for b in p["badges"])
        facts = "".join(f"<li>{esc(f)}</li>" for f in p["facts"])
        cards.append(f"""<article class="card" id="{p['slug']}">
  <a class="cover" href="{p['slug']}/" aria-label="{esc(p['h1'])} details"><img src="img/{p['img']}" alt="{esc(p['img_alt'])}" width="1260" height="1000" loading="lazy"></a>
  <div class="card-body">
    <div class="badges">{badges}</div>
    <h2><a href="{p['slug']}/">{p['card_title']}</a></h2>
    <p class="blurb">{esc(p['card_blurb'])}</p>
    <ul class="facts">{facts}</ul>
    <div class="actions">
      <a class="btn primary" href="{dl}" rel="noopener" download>⬇ Download free · ZIP · {p['size']}</a>
      <a class="btn" href="{p['slug']}/">Details →</a>
    </div>
  </div>
</article>""")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="5 Free Creator Packs — direct download, no signup">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta name="keywords" content="free svg icons, free low poly 3d models, free jlpt anki deck, free excel templates, free luts, free creator packs, free digital downloads">
<script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False)}
</script>
<style>{CSS}</style>
</head>
<body>
{header(1)}
<main class="wrap">
  <section class="hero">
    <span class="eyebrow">Free download · no signup · no paywall</span>
    <h1>5 Free Creator Packs</h1>
    <p class="lead">Five original packs for designers, developers, video editors, Japanese learners and small-business owners — released <strong>free of charge</strong>. Click a button and the ZIP downloads straight from GitHub. No account, no email, no checkout.</p>
    <div class="stats">
      <span class="stat"><b>5</b> packs</span>
      <span class="stat"><b>80</b> SVG icons &amp; badges</span>
      <span class="stat"><b>10</b> low-poly 3D models</span>
      <span class="stat"><b>200</b> JLPT Anki cards</span>
      <span class="stat"><b>2</b> Excel workbooks</span>
      <span class="stat"><b>10</b> cinema 3D LUTs</span>
      <span class="stat"><b>{UPDATED}</b> updated</span>
    </div>
  </section>

  <section class="grid" aria-label="The 5 free packs">
{chr(10).join(cards)}
  </section>

  {api_band()}

  {network_band()}

  {footer(1)}
</main>
<script>{THEME_JS}</script>
</body>
</html>
"""


def build_pack(p: dict) -> str:
    depth = 2
    pfx = "../" * depth
    canonical = f"{FREE}{p['slug']}/"
    dl = f"{RELEASE_DL}/{p['file']}"
    img_url = f"{FREE}img/{p['img']}"
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": canonical, "url": canonical, "name": p["page_title"],
             "description": p["tagline"], "isPartOf": {"@id": HUB}, "dateModified": UPDATED},
            {"@type": "Product", "name": p["h1"], "description": p["tagline"], "image": img_url,
             "sku": p["file"], "category": "Digital download / creative assets",
             "brand": {"@type": "Brand", "name": "WorkflowRefugee"},
             "isAccessibleForFree": True,
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                        "availability": "https://schema.org/InStock", "url": dl,
                        "priceValidUntil": "2027-12-31"},
             "downloadUrl": dl, "fileSize": f"{p['size_bytes']} bytes",
             "encodingFormat": "application/zip", "sha256": p["sha256"]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Free Creator Packs", "item": FREE},
                {"@type": "ListItem", "position": 2, "name": p["h1"], "item": canonical},
            ]},
        ],
    }
    badges = '<span class="badge free">Free · $0</span>' + "".join(f'<span class="badge">{esc(b)}</span>' for b in p["badges"])
    facts = "".join(f"<li>{esc(f)}</li>" for f in p["facts"])
    inside = "".join(f"<li>{x}</li>" for x in p["what_inside"])
    steps = "".join(f"<li>{x}</li>" for x in p["how_to"])
    cats_html = ""
    if p.get("categories"):
        cat_cards = "".join(f'<div class="cat"><b>{esc(name)} ({n})</b><br>{esc(items)}</div>' for name, n, items in p["categories"])
        cats_html = f"""<section class="panel">
  <h2>Icon categories (40 icons)</h2>
  <div class="cat-grid">{cat_cards}</div>
</section>"""
    preview_blocks = ""
    if p["slug"] == "svg-icons":
        preview_blocks = f'<img class="preview-img" src="../img/svg-preview-sheet.png" alt="Preview sheet of all 40 SVG icons and 40 badges" width="1014" height="1406" loading="lazy">'
    elif p["slug"] == "low-poly-desk-props":
        preview_blocks = f'<img class="preview-img" src="../img/low-poly-preview-sheet.png" alt="Isometric contact sheet of the 10 low-poly desk prop models" width="2506" height="1242" loading="lazy">'
    elif p["slug"] == "cinema-lut-pack":
        preview_blocks = (f'<img class="preview-img" src="../img/cinema-lut-contact-sheet.jpg" alt="Before/after contact sheet with the Teal &amp; Orange Cinema LUT" loading="lazy">'
                          f'<img class="preview-img" src="../img/cinema-lut-contact-sheet-2.jpg" alt="Before/after contact sheet on the Golden Coast test scene" loading="lazy">')

    others = [q for q in PACKS if q["slug"] != p["slug"]]
    other_links = " · ".join(f'<a href="../{q["slug"]}/">{esc(q["card_title"])}</a>' for q in others)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p['page_title'])}</title>
<meta name="description" content="{esc(p['tagline'])}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(p['page_title'])}">
<meta property="og:description" content="{esc(p['tagline'])}">
<meta property="og:type" content="product">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{img_url}">
<meta name="keywords" content="{esc(p['keywords'])}">
<script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False)}
</script>
<style>{CSS}</style>
</head>
<body>
{header(depth)}
<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{pfx}free-packs/">Free Creator Packs</a> / {esc(p['h1'])}</nav>
  <section class="pack-hero">
    <div>
      <div class="badges">{badges}</div>
      <h1>{p['h1']}</h1>
      <p class="tagline">{esc(p['tagline'])}</p>
      <div class="actions">
        <a class="btn primary big" href="{dl}" rel="noopener" download>⬇ Download free · ZIP · {p['size']}</a>
        <a class="btn" href="{RELEASE_URL}" rel="noopener" target="_blank">View on GitHub Releases</a>
      </div>
      <ul class="facts" style="margin-top:14px">{facts}</ul>
      <table class="meta-table">
        <tbody>
          <tr><td>File</td><td><code>{p['file']}</code></td></tr>
          <tr><td>Size</td><td>{p['size']} ({p['size_bytes']:,} bytes)</td></tr>
          <tr><td>SHA-256</td><td><code>{p['sha256']}</code></td></tr>
          <tr><td>Price</td><td>$0 — free direct download, no signup</td></tr>
          <tr><td>Updated</td><td>{UPDATED}</td></tr>
        </tbody>
      </table>
    </div>
    <div>
      <div class="cover"><img src="../img/{p['img']}" alt="{esc(p['img_alt'])}" width="1260" height="1000"></div>
      {preview_blocks}
    </div>
  </section>

  <section class="panel">
    <h2>What's inside the ZIP</h2>
    <ul>{inside}</ul>
  </section>

  {cats_html}

  <section class="panel">
    <h2>How to use it</h2>
    <ol>{steps}</ol>
  </section>

  <section class="panel">
    <h2>Verified &amp; licence</h2>
    <p style="font-size:13.5px;color:var(--muted);margin:0 0 8px"><strong style="color:var(--text)">Verified:</strong> {esc(p['verified'])}</p>
    <p style="font-size:13.5px;color:var(--muted);margin:0"><strong style="color:var(--text)">Licence:</strong> {esc(p['license'])}</p>
  </section>

  {api_band()}

  {network_band()}

  <section class="panel">
    <h2>More free packs</h2>
    <p style="font-size:13.5px;color:var(--muted);margin:0">{other_links} · <a href="{pfx}free-packs/">All 5 packs</a></p>
  </section>

  {footer(depth)}
</main>
<script>{THEME_JS}</script>
</body>
</html>
"""


def build_json() -> dict:
    return {
        "name": "Free Creator Packs",
        "version": "1.0.0",
        "updated": UPDATED,
        "url": FREE,
        "hub": HUB,
        "release": RELEASE_URL,
        "price": "0 USD (free direct download, no signup)",
        "license_note": "See the LICENSE file inside each ZIP.",
        "packs": [
            {
                "slug": p["slug"],
                "name": p["h1"].replace("&amp;", "&"),
                "page": f"{FREE}{p['slug']}/",
                "download": f"{RELEASE_DL}/{p['file']}",
                "file": p["file"],
                "size_bytes": p["size_bytes"],
                "sha256": p["sha256"],
                "keywords": p["keywords"],
            }
            for p in PACKS
        ],
        "apis": [
            {"name": a["name"].replace("&amp;", "&"), "url": a["url"], "payg_per_call_usd": 0.0228,
             "free_trial": "50 calls / 7 days"}
            for a in API_CARDS
        ],
        "cross_link": {"kr_fiscal_check": FISCAL_URL, "b2b_api_mcp_hub": HUB},
    }


def main() -> None:
    out = ROOT / "free-packs"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(build_index(), encoding="utf-8")
    for p in PACKS:
        d = out / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(build_pack(p), encoding="utf-8")
    (out / "free-packs.json").write_text(json.dumps(build_json(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built free-packs hub: 1 index + {len(PACKS)} pack pages -> {out}")


if __name__ == "__main__":
    main()
