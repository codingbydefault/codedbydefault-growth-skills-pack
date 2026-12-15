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

## Principles

1. **Tokens before layouts.** Every color/font/logo/spacing choice lives in
   one `brand.json`. Layouts read tokens; nothing is hard-coded per post.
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
  "size": { "w": 1080, "h": 1350 }
}
```

### 2. The six archetypes

| # | Archetype | Job | Layout |
|---|---|---|---|
| 1 | **Hook statement** | stop the scroll | kicker + huge 3-line headline + subline |
| 2 | **Teach list** | saves | numbered/hook headline + short list zone |
| 3 | **Before → After** | prove change | split panels, arrow, result headline |
| 4 | **Proof/demo** | show it works | device/frame zone + result headline |
| 5 | **Offer/CTA** | convert | headline + single CTA chip (`DM "WORD"`) |
| 6 | **Quote/Connect** | personality | big quote, mascot/photo zone, attribution |

Every archetype: 4:5 (1080×1350) primary; 1:1 and 9:16 variants by
re-cropping the same SVG viewBox (note safe zones; keep headline in the
center 70%).

### 3. Render (never hand-draw per post)

Use `scripts/render.py` (SVG → PNG via rsvg-convert) or any SVG pipeline:

```bash
python3 scripts/render.py --brand brand.json --layout hook \
  --kicker "STOP DOING THIS" --lines "YOUR ADMIN|ATE YOUR|EVENING." \
  --sub "Again. Let's fix that." --out out/hook.png
```

The script auto-fits headline size (≤104px, shrink to fit 920px width),
applies glow/gradient from tokens, footer logo lockup + handle.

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

- [ ] All six archetypes rendered, text spell-checked character-for-character
- [ ] Headline fits without touching edges at the longest realistic line
- [ ] Contrast: headline ≥7:1, body ≥4.5:1 against its background
- [ ] Logo/handle legible at thumbnail size, inside safe area
- [ ] No placeholder text left in examples (`{{...}}` only in `layouts/`)
- [ ] SVG sources open in any editor; fonts are free/embedded by name
- [ ] 1:1 + 9:16 crops keep headline + CTA visible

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

- [ ] brand.jsonComplete and every layout reads from it
- [ ] Six archetypes delivered as SVG + PNG, text verified
- [ ] Fit/contrast/safe-area checks passed
- [ ] README lets a non-designer swap text and colors unaided
- [ ] Zero one-off hard-coded posts; everything regenerates from tokens

## Related Skills

- `instagram-growth` (strategy/calendar these templates get posted with)
- `brand-voice` (words), `content-engine` (multi-platform adaptation)
- `hallmark` / `impeccable` (web design systems, same token thinking)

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
