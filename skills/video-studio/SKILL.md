---
name: video-studio
description: Produce professional vertical short videos (Reels/Shorts/TikTok) for brands in brand-reference/ — hook-first scripts, screen demos, burned-in brand captions, ffmpeg assembly, and export QA. Use when asked to make, script, edit, or finish a short-form video.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Video Studio

Short-form video, produced like a system: brand tokens in, publish-ready
9:16 out. Brand source of truth: `brand-reference/<brand>/brand.json`
(`video` block: aspect, fps, caption style, intro/outro + pinned `logo.primary`).
Before any render/assembly: `python3 tools/brand_guard.py check --slug <brand>`
must PASS; use the pinned logo file for the intro/outro/watermark overlay, never
a copy or another brand's mark. Re-read brand.json each run so updates flow
through automatically.

## When to Use

- "Make a Reel/Short/TikTok for <brand>"
- "Turn this demo/screen recording into a post"
- "Script + finish this video: hook, captions, export"

## Production routes

| Route | Content | Notes |
|---|---|---|
| **A. Screen demo** | software/proflow walkthroughs | record screen, zoom beats, cursor emphasis; voiceover separate track |
| **B. Template montage** | poster → motion (zoom/pan/fades) + text cards | ffmpeg from `social-template-builder` PNGs; cheapest, always on-brand |
| **C. AI generated clips** | hero shots, B-roll, mascot motion | generator per shot, then assemble; check faces/hands |
| **D. Slideshow Reel** | carousels animated | stills + timed cards + captions |

Default for CodedByDefault (no face, ~2 h/week): **A + B**.

## Script structure (15–45 s)
Hook spoken + on-screen (0–1.5 s) → payoff promise → ≤3 beats →
loop ending or ONE CTA. One idea per video. Write the script before filming;
read it aloud, cut anything you wouldn't say.

## Assembly (ffmpeg recipes in `references/ffmpeg-recipes.md`)
- Normalize: 1080×1920, 30 fps, H.264, CRF 18–20
- Burned-in captions: brand font, accent highlight on keywords, bottom-center
  safe zone (above platform UI: keep text y < 1500/1920)
- Audio: voiceover −14 LUFS integrated, music ducked −18 dB under voice
- Intro sting ≤1 s (brand token colors/logo), outro handle card ≥1.5 s

## QA before "done"
- [ ] Hook lands in first 1.5 s, spoken AND on-screen
- [ ] Captions 100% accurate (auto-captions corrected by a human pass)
- [ ] No text under platform UI (bottom 420px, right rail, top 220px)
- [ ] Colors/fonts/logo match brand.json; outro shows handle + CTA
- [ ] Loudness checked, no clipping; file plays start→finish, loop point clean
- [ ] Export named: `<brand>_<date>_<slug>_9x16.mp4` + script/caption .txt/png alongside

## Guardrails
- No face/voice cloning of real people without consent; AI clips labeled per platform rules when required (#ad for paid collabs).
- Music: licensed/royalty-free only. Screen demos: blur secrets/PII before export.
- Publishing is a separate, approved step (`short-video-distribution` skill).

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
