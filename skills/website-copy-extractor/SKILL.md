---
name: website-copy-extractor
description: Build a complete brand folder from an existing website AND extract its real text — download logo files, detect palette (hex) and fonts from CSS, inventory headings/body copy/CTAs/claims/metadata into brand-reference/. Use before any website rewrite/redesign, or to audit what a site actually says and looks like today.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Website Copy Extractor

Step 1 of the website pipeline: **see what the site really says** before
anyone rewrites a word. Output is a faithful inventory — no polishing,
no inventing, claims flagged with their evidence status.

## Workflow

### 0. Build the brand folder first (logo, colors, fonts)
```bash
python3 scripts/brand_from_site.py https://example.com --out ../../brand-reference/<brand>-website
```
Downloads logo/favicon/og-image candidates into `logo/`, ranks palette hexes
from inline+linked CSS into `PALETTE.md`, font stacks into `FONTS.md`, and
writes a contract-shaped `brand.json` (detected values under `detected/`).
**Never silently overwrite an existing curated brand.json** — write to
`<brand>-website/` or `<brand>/website/` for founder review when tokens differ
(e.g. site palette vs social palette is a real finding, surface it).

1. **Discover pages:** fetch `/sitemap.xml` (+ `/robots.txt` sitemap lines);
   fall back to homepage links. Cap at 50 pages unless told otherwise.
2. **Extract per page** (`scripts/extract.py`):
   - `<title>`, meta description, headings h1–h3 in order
   - visible body text blocks (nav/header/footer excluded, noted separately)
   - CTAs (button/link texts with hrefs)
   - images (src + alt), language detected per page
3. **Inventory** (`content-inventory.md` + `.json`):
   per page: URL, title, headings outline, full text, CTA list —
   plus a claims table: every factual claim (numbers, clients, results)
   quoted verbatim with `VERIFIED / UNVERIFIED / CONTRADICTED` flag.
   Unverified claims are inputs for the rewriter's questions, never copy.
4. **Report:** page count, word counts, language mix, duplicate/boilerplate
   detected, stale dates, missing metadata.

## Usage

```bash
python3 scripts/extract.py https://example.com --out ./inventory/
# -> inventory/content-inventory.md + content-inventory.json
```

Static HTML only (stdlib parser). JS-rendered sites: also run the site in
the browser and save rendered HTML, or accept partial extraction and say so
in the report. Never claim "full text" for a JS shell.

## Output contract (consumed by website-upgrader + image/video/template skills)
Brand folder (`brand.json`, `logo/`, `PALETTE.md`, `FONTS.md`) + text inventory:
`content-inventory.json`: `{pages:[{url,title,meta,headings[],blocks[],ctas[],images[]}], claims:[{text,page,status}]}`

## Guardrails
Read-only: extraction never modifies the site. Respect robots; small sites
only. Personal data in text (emails/names) stays in the inventory file —
don't paste into chat/outputs meant for publication without need.
