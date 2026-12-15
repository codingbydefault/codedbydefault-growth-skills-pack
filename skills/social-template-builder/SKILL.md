---
name: social-template-builder
description: Build beautiful, reusable social-media template systems (parameterized layouts, brand tokens, editable exports) that can be white-labeled for any business — not one-off posts. Use when asked for templates, a brand kit for socials, consistent post designs, carousel/Reel-cover systems, or designs other businesses/clients can reuse.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Social Template Builder

Build **template systems**, not posts. A template system = six layout
archetypes + one brand token file + editable exports, so any business can
produce on-brand posts in minutes, forever, without a designer on call.

## When to Use

- "Make us templates we can reuse" / "a template pack for clients"
- "Our posts look random — build a consistent design system"
- "White-label social templates for <business type>"
- "Carousel/Reel covers that look designed, not generated"

## Brand folder = single source of truth (all agents)

Read tokens **and the canonical logo** from
`brand-reference/<brand>/brand.json`; never from a copied/stale file and never
from another brand. Before rendering run:

```bash
python3 tools/brand_guard.py check --brand-reference brand-reference --slug <brand>
```

`brand.json` carries `logo.primary` (path inside the brand folder) + `logo.sha256`
+ `logo.updated`. `render.py` refuses to render if the logo is missing, escapes
the folder, or the hash no longer matches — re-pin only after founder
confirmation of the chosen file:

```bash
python3 tools/brand_guard.py pin --brand-reference brand-reference --slug <brand> --logo logo/<file>
```

**Client/project brand logos and colors are untouchable** — never recolor,
redraw, or restyle another brand's logo/identity; token changes scope to the
selected brand's own files/sections only. If the website and socials use a
different mark, surface the choice to the founder before pinning.

## Principles

1. **Tokens + canonical logo before layouts.** Every color/font/logo/spacing
   choice lives in one `brand.json` (logo pinned by hash). Layouts read tokens;
   nothing is hard-coded per post.
2. **Six archetypes cover ~90% of posting** (below). More layouts = more
   inconsistency. Add a seventh only with evidence.
3. **Text is sacred.** AI image generators mangle text. Templates render
   text as real text (SVG→PNG) — crisp, spell-checked, editable. Imagery is
   optional decoration; typography carries the message.
4. **Editable beats locked.** Always deliver the SVG source alongside PNG.
   Anyone can re-open, re-text, re-brand.
5. **Fit is a feature.** Auto-shrink headline size to fit the longest line;
   check contrast (WCAG AA on body text); keep logo in the footer safe area.
6. **Reuse ≠ repetition.** Same grid/palette/type, varied composition per
   archetype (left/right/center, photo vs flat, mascot vs none).

## Inputs (ask only what's missing)

1. Business name, one-line offer, audience
2. Logo file (or wordmark text) + handle
3. Brand colors (or "derive from logo") + vibe (bold/calm/playful/premium)
4. Font preference (default: Noto Sans Black/Bold — free, everywhere)
5. Demo content: 1 real headline per archetype if available, else lorem-style
   placeholders marked `{{LIKE_THIS}}`

## Workflow

### 1. Brand tokens (`brand.json`)

```json
{
  "business": "CodedByDefault",
  "handle": "@codedbydefault",
  "logo_text": "<CBD/> | CodedByDefault",
  "colors": { "bg": "#0A0F0E", "bg2": "#0D1512", "accent": "#2DD4BF",
              "text": "#F4FBF9", "muted": "#8FB5AD" },
  "fonts": { "head": "Noto Sans Black", "body": "Noto Sans" },
  "size": { "w": 1080, "h": 1350 },
  "logo": { "primary": "logo/logo.png", "sha256": "<pinned hash>", "updated": "YYYY-MM-DD" }
}
```

Pin the logo with `brand_guard.py pin` (it fills `logo.primary/sha256/updated`).

### 2. The six archetypes

| # | Archetype (`--layout`) | Job | Layout / flags |
|---|---|---|---|
| 1 | **Hook statement** (`hook`) | stop the scroll | kicker + huge 3-line headline + subline |
| 2 | **Teach list** (`teach`) | saves | headline + numbered `--items "a|b|c"` list zone |
| 3 | **Before → After** (`beforeafter`) | prove change | split panels `--before "..." --after "..."` + result headline |
| 4 | **Proof/demo** (`proof`) | show it works | `--image screenshot.png` (clipped) or `--zone-text` + result headline |
| 5 | **Offer/CTA** (`offer`) | convert | headline + single CTA chip (`DM "WORD"`) |
| 6 | **Quote/Connect** (`quote`) | personality | big quote lines + `--quote-by "Name"` |

Every archetype: 4:5 1080×1350 (`--format feed`, default); 1:1 1080×1080
(`--format square`) and 9:16 1080×1920 (`--format story`, content kept out of
top 250px/bottom 320px UI zones) use the same layout/tokens. The footer renders
the **pinned brand logo image** + handle; `logo_text` is only a text fallback
(`--allow-text-logo`, drafts only).

### 3. Render (never hand-draw per post)

Use `scripts/render.py` (SVG → PNG via rsvg-convert) or any SVG pipeline:

```bash
python3 scripts/render.py --brand ../../brand-reference/<brand>/brand.json \
  --layout hook --format feed --kicker "STOP DOING THIS" \
  --lines "YOUR ADMIN|ATE YOUR|EVENING." --sub "Again. Let's fix that." \
  --cta 'DM "AUDIT"' --out out/hook.png

python3 scripts/render.py --brand ../../brand-reference/<brand>/brand.json \
  --layout beforeafter --lines "FROM CHAOS TO ONE FLOW" \
  --before "Offerte in Word" --after "Offerte in 1 klik" --out out/beforeafter.png
```

The script auto-fits headline size, escapes all text, derives panel/CTA colors
from tokens (no hard-coded hexes), embeds the proof image, verifies the logo
hash, and writes `out.svg` + `out.png`.

### 4. Client white-label kit (the deliverable)

For each business deliver a folder:

```
<client>-templates/
  brand.json            # their tokens
  layouts/              # .svg sources (editable)
  png/                  # 4:5 exports (+1:1, 9:16)
  README.md             # how to swap text/logo/colors, font links
  examples/             # 6 filled examples (one per archetype, real copy)
```

### 5. QA checklist (all must pass before delivery)

- [ ] **brand_guard.py check --slug <brand> PASS** (canonical logo/color hash)
- [ ] All six archetypes rendered, text spell-checked character-for-character
- [ ] Pinned logo image rendered in footer (not a text-only fallback); fits safe area
- [ ] Headline fits without touching edges at the longest realistic line
- [ ] Contrast: headline ≥7:1, body ≥4.5:1 against its background
- [ ] Handle legible at thumbnail size, inside safe area
- [ ] No placeholder text left in examples (`{{...}}` only in `layouts/`)
- [ ] SVG sources open in any editor; fonts are free/embedded by name
- [ ] 1:1 + 9:16 crops keep headline + CTA + logo in safe areas

## Business-type starter kits (suggested defaults)

Adapt palette/vibe per niche; keep the system identical:

- **Local services (cleaning/trades/garages):** bold headline, before/after
  + booking CTA (`DM "BOOK"`), trust colors (deep green/navy + amber)
- **Coaches/creators:** statement + list heavy, personal-photo zone,
  `DM "START"` chips
- **Food/café:** warm palette, big type over photo zone, menu/offer archetype
- **Health/physio:** calm palette, educational list layouts, no cure claims
- **SaaS/tech:** dark + glow (our CBD system), demo archetype leads

Details: `references/design-rules.md` (type scale, spacing, contrast).

## Guardrails

- **Client/project brand logos and colors are untouchable** — never recolor, redraw, or restyle another brand's logo/identity; token changes scope to the selected brand's own files/sections only.


- No invented claims/results inside example copy — placeholders or real,
  sourced copy only; health/finance niches: no guaranteed outcomes.
- Client logos/trademarks only with their permission; demo brands labeled DEMO.
- Free fonts only (Noto/Inter/Montserrat…) unless the client supplies licensed ones.
- Templates never auto-post; publishing stays a separate, approved step.

## Quality checklist (skill)

- [ ] brand.json complete and every layout reads from it (tokens + pinned logo)
- [ ] Six archetypes delivered as SVG + PNG, text verified
- [ ] Fit/contrast/safe-area/logo checks passed
- [ ] README lets a non-designer swap text and colors unaided
- [ ] Zero one-off hard-coded posts; everything regenerates from tokens

## Related Skills

- `instagram-growth` (strategy/calendar these templates get posted with)
- `brand-voice` (words), `content-engine` (multi-platform adaptation)
- `growth-team` (full takeover orchestration + standing social manager)
- `hallmark` / `impeccable` (web design systems, same token thinking)

## Brand folder guard

Every layout render reads `brand-reference/<slug>/brand.json` only. `render.py`
verifies the pinned logo file + sha256 and refuses to render on missing/mismatch;
update the logo once via `tools/brand_guard.py pin` after founder confirmation
and all templates/covers get the new logo on the next render. Never edit a logo
file in place or use another brand's tokens.

## Anti-slop output gate

Before shipping output, run the pack-wide gate in `docs/anti-slop.md`:
(1) category-guess test — if tone/aesthetic is obvious from the niche alone,
rework; (2) swap test — if it would fit a competitor unchanged, lead with the
one uniquely true receipt instead; (3) no unchosen template defaults (icon-card
grids, hero metrics, eyebrow kickers, gradient text, emoji-as-icons); then
verify by looking at the rendered/exported result at shipping size. Brand
tokens/voice profile in `brand-reference/` win over this gate; factual copy
is never replaced and claims never added without asking.

## Output-QA evidence (required)

Before calling output done: export/render the deliverable, run
`python3 tools/output-qa.py` from the pack root on it (plus type-specific
checks in `docs/output-qa.md` — aspect/min-width for images/frames,
screenshot + contrast for sites), inspect the rendered result, fix every
FAIL and re-run. Report files checked + QA outcome in your delivery.
No QA pass = not finished.
