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

**The brand folder is the single source of truth for every agent.** Write to
`brand-reference/<brand>/website/` (curated brand tokens stay in
`brand-reference/<brand>/brand.json`; never silently overwrite curated tokens
or logos). If the folder does not exist yet, create `brand-reference/<brand>/`
with `logo/`, `references/` and `website/` first; the extractor output goes in
`website/`.

```bash
python3 scripts/brand_from_site.py https://example.com --out ../../brand-reference/<brand>/website
```

Downloads logo/favicon/og-image candidates into `website/logo/`, ranks palette
hexes from inline+linked CSS into `PALETTE.md`, font stacks into `FONTS.md`,
and writes a contract-shaped `brand.json` with detected values under
`detected/` plus its own `source`. **A favicon/og-image is only a candidate,
not automatically the official logo** — the founder/curator picks the real
logo, copies it to `brand-reference/<brand>/logo/`, and pins it with
`tools/brand_guard.py pin --brand-reference brand-reference --slug <brand> --logo logo/<file>`
so all agents render the exact same logo. Never copy/edit/borrow a logo from
another brand; if the site palette differs from socials, surface it as a
finding/decision instead of unifying silently.

1. **Discover pages:** fetch `/sitemap.xml` (+ `/robots.txt` sitemap lines);
   fall back to homepage links. Cap at 50 pages unless told otherwise.
2. **Extract per page** (`scripts/extract.py`):
   - `<title>`, meta description, headings h1–h3 in order
   - visible body text blocks (nav/header/footer excluded, noted separately)
   - CTAs (link anchors that look like buttons/CTA plus `<button>` elements)
     with `kind`, `href`, `anchor_only` flag; record **forms** separately
     (`action`, `method`, fields) and all links.
   - images (src + alt), language detected per page
   - `content-inventory.json` shape: `{base,pages:[{url,title,meta,headings[],blocks[],ctas[],images[],links[],forms[]}],claims:[{text,page,status}]}`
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

**CTA/forms caveat:** an anchor-only `#...` CTA or a missing form in the static
inventory is a *candidate finding*, not proof of a dead CTA — JS modals/forms
and rendered DOM often differ. Verify in a browser/screenshot before writing
"broken CTA" in a report; mark the claim `verify in browser` when unverified.

## Output contract (consumed by website-upgrader + image/video/template skills)
Brand folder (`brand.json`, `logo/`, `PALETTE.md`, `FONTS.md`, `website/`) +
text inventory: `content-inventory.json` with pages incl. `ctas`, `links`,
`forms` and `claims` status flags. The curated logo is pinned via
`brand_guard.py` inside `<brand>/brand.json`; downstream agents never copy
their own logo variant.

## Guardrails
Read-only: extraction never modifies the site. Respect robots; small sites
only. Personal data in text (emails/names) stays in the inventory file —
don't paste into chat/outputs meant for publication without need.
