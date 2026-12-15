---
name: image-studio
description: Produce professional social images (feed posts, covers, carousels, thumbnails) from the shared brand-reference folder — palette, fonts, logo and style tokens drive every generation. Use when asked to create, edit, or art-direct images/photos/graphics for a brand in brand-reference/.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Image Studio

Professional images, on-brand by construction. The source of truth is
`brand-reference/<brand>/brand.json` — colors, fonts, logo, ratios, style,
voice. **Load the brand first; generate second.** Never invent brand colors.

## When to Use

- "Make an image/poster/cover/thumbnail for <brand>"
- "Generate a product/lifestyle/hero image in our style"
- "Edit this photo into our brand look"

## Workflow

### 1. Load brand reference
Read `brand-reference/<brand>/brand.json` (+ `references/` images for style
matching). If the brand folder doesn't exist, create it from
`brand-reference/_template-brand/` before generating anything. Pin the official
logo (`tools/brand_guard.py pin`) and run `tools/brand_guard.py check` first;
the logo path comes only from `brand.json` → `logo.primary`, never from another
brand or a local copy. Re-read brand.json every run so a logo/token update is
picked up automatically.

### 2. Pick the production route (by content type)

| Route | Use for | Tool |
|---|---|---|
| **A. Text poster/template** | headlines, offers, teach lists, quotes | `social-template-builder` renderer (SVG→PNG) — text always real, never AI-drawn |
| **B. AI illustration/photo** | hero scenes, mascots, product shots, backgrounds | image generator with the prompt recipe below; if unavailable/balance-less, emit a **ChatGPT prompt pack** (`image-prompts.md` pattern) |
| **C. Photo edit** | real photos → brand grade | generator edit mode with reference image + brand tokens, or ffmpeg/ImageMagick grade (palette, vignette, glow) |

### 3. Prompt recipe (route B/C)
Always include, in this order:
1. Ratio + placement ("Vertical 4:5, 1080×1350, headline zone top third")
2. Brand palette by hex (`bg #0A0F0E, accent #2DD4BF glow, text #F4FBF9`)
3. Subject + mood, one sentence each
4. Style anchor ("clean modern flat illustration, premium, negative space")
5. Text discipline: either NO text, or exact strings in quotes + "spelled EXACTLY"
6. Exclusions: no watermark, no extra letters, no tiny UI text

### 4. Compose with templates when text matters
Route A output wins whenever words carry the message. Combine: AI scene as
background zone → template renderer overlays headline/CTA/footer from tokens.

### 5. QA before delivery
- [ ] Palette matches brand.json hexes (eyeball + reference images side by side)
- [ ] All text spell-checked character-for-character (regenerate, don't patch AI text)
- [ ] Logo/handle in footer safe area, legible at thumbnail size
- [ ] Contrast AA for any text overlay; headline zone uncluttered
- [ ] Correct ratio/export size; SVG/source saved next to PNG when templated
- [ ] Saved under the brand's assets with a dated, descriptive name

## Brand folder contract

`brand-reference/<brand>/` must contain: `brand.json` (colors/fonts/logo/
ratios/style/voice; pinned `logo.primary` + `sha256` + `updated`), `logo/`,
`references/` (approved examples), `voice-profile.md` when available. New brand?
Copy `_template-brand/`, fill tokens, add 2–4 reference images, pin the official
logo with `brand_guard.py`, then generate. All agents read this folder by slug;
never copy logo/tokens into a skill or another brand's folder.

## Guardrails

- **Client/project brand logos and colors are untouchable** — never recolor, redraw, or restyle another brand's logo/identity; token changes scope to the selected brand's own files/sections only.


- No competing-brand logos, no invented products/prices/results in imagery.
- Faces/people: AI-generated or consented only; no real-person impersonation.
- Health/finance: no before/after outcome imagery implying guaranteed results.
- If the generator is unavailable, ship the prompt pack — never fake-render
  text with a raster hack and call it editable.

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
