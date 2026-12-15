---
name: stories-reels
description: Run Instagram Stories and Reels as one system — daily Story sequences (polls, questions, behind-the-scenes, DM openers), highlight architecture, and hook-first Reels (script, retention beats, covers, series, collabs). Use for story calendars, Reel scripts, poll/question prompts, or a Stories+Reels growth routine for any brand in brand-reference/.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Stories & Reels

Stories keep followers warm and open DMs. Reels bring new people in.
Run them as one system: Reels discover, Stories convert attention into
conversations, Highlights make the profile self-explaining. Brand tokens
(colors/fonts/logo) and voice come only from `brand-reference/<slug>/`
(`brand.json` with pinned `logo.primary`/`sha256`, `voice-profile.md`). Run
`tools/brand_guard.py check --slug <slug>` before rendering any Story/Reel
cover; render covers/frames with `social-template-builder/scripts/render.py`
(format story: 1080×1920, feed cover: 1080×1350) so the pinned logo and tokens
are applied automatically. Never reuse a logo from another brand or a stale copy.

## When to Use

- "Make stories for today/this week" / "a Story calendar"
- "Give me poll/question ideas for my niche"
- "Script a Reel" / "why did my Reel flop"
- "Set up highlights" / "what should I pin/story every day"

## Part 1 — Stories (daily habit, low production)

### The 3-frame daily sequence (15 min)
1. **Frame 1 — Hook/opener:** poll, quiz, or binary choice
   ("Quote in Word or fully automated?" / "Planning in Excel or chaos?")
2. **Frame 2 — Value/proof:** one screen demo, before/after, or hot take
3. **Frame 3 — Reply prompt:** question sticker or "reply X" — every
   sequence ends with somewhere for a DM to start.

Rules: ≤5 frames per sequence · big readable type (template-rendered 9:16) ·
one idea per frame · reply to every response within the day, with a question
back · repost shares/answers (with permission) the same day.

### Story formats that work (rotate, don't repeat daily)
- **This-or-that poll** — low effort, algorithm-friendly taps
- **Question box** — harvest real objections → tomorrow's content
- **Behind the scenes** — build/work in progress, hands/screen only is fine
- **FAQ serial** — one question per day, saved to FAQ highlight after
- **Countdown/event** — launch, webinar, delivery day
- **Customer/peer shout-out** — with permission, tag them (they reshare)

### Highlights architecture (profile permanent shelf)
Start Here · Demos/Work · Offer/How to start · FAQ · Reviews (consented).
Cover = one icon + label ≥ thumbnail-readable. Refresh covers when grid
rebands; archive stale highlights rather than deleting viewer trust.

Full prompt bank: `references/story-prompts.md`.

## Part 2 — Reels (discovery engine)

### Non-negotiables
- Hook spoken + on-screen in first **1.5 s**; one idea; 15–45 s default
- Structure: Hook → payoff promise → ≤3 beats → loop line or ONE CTA
- Captions burned in (brand style from brand.json `video.caption_style`)
- Cover frame: ≤6 words, readable at grid-thumbnail size (use
  `social-template-builder` proof/hook layouts at 4:5 for the cover)
- Post the useful version, not a teaser. Judge at **48 h**, never 1 h.

### Retention levers (in order of impact)
1. Payoff moved earlier (promise kept by second 5)
2. Pattern interrupts every 3–5 s (cut, zoom, new on-screen text)
3. Open loops ("…and the third one is the expensive one")
4. Loop ending (last line connects to first)
5. Series framing ("Part 2 tomorrow" only if Part 2 actually ships)

### Series & collabs (compounding reach)
- Turn every winner into a numbered series; comments asking for "part 2"
  are a prioritization signal, not a compliment.
- Collab posts with non-competitor peers (same audience): permission how,
  shared credit, both accounts' CTAs honored. No engagement pods, ever.

### Reel → Story hand-off (the system loop)
Reel posts → same-day Story: poll about the Reel's claim + question sticker
feeding DMs → best answers become next Reel's hook. Stories feed Reels,
Reels feed followers, followers feed Stories.

### Production routes
Screen demos & template montages via `video-studio`; text covers via
`social-template-builder`; captions/scripts in brand voice
(`brand-voice` profile). Hook bank: `references/reel-hooks.md`.

## Weekly rhythm (fits ~2 hrs/week)
- Mon: Reel 1 (Teach) + Story sequence (poll on Reel claim)
- Wed: Story sequence (BTS/FAQ) — 10 min
- Fri: Reel 2 (Prove/Convert alternating) + Story (question box)
- Sun: 15-min analytics (see below)

## Analytics (per format, then funnel)
- Reels: non-follower reach %, completion %, saves, shares, profile taps
- Stories: taps-forward vs replies ratio, sticker votes, DM starts
- Diagnosis: low reach→hook · reach/min completion→payoff too late ·
  views/no profile taps→profile/cover · story views/no replies→opener weak
- Log weekly (Post 2 format in `instagram-growth` analytics reference).

## Quality checklist
- [ ] Every Story sequence ends with a reply prompt
- [ ] Reel hook <1.5 s, one idea, one CTA, payoff by second 5
- [ ] Brand tokens + voice profile applied (no generic AI copy)
- [ ] Covers/highlight-covers legible at thumbnail size
- [ ] Replies answered same-day; collabs/shout-outs consented
- [ ] 48h judgment + weekly log entry written

## Guardrails
No auto-posting/auto-reply bots, no pods, no bought engagement, no promised
numbers. Health/finance: educational only, no guaranteed outcomes on screen.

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

Before calling output done: render/export every Story frame, Reel cover and
poster, run `output-qa.py` on each file (`--min-width 1080 --aspect 9:16` for
stories/Reel covers, `--aspect 4:5` for feed covers), confirm
`brand_guard.py check --slug <brand>` PASSes and that the pinned logo is visible
in the footer safe area, inspect the rendered result, fix every FAIL/visual
defect and re-run. Report files checked + QA outcome in your delivery. No QA
pass = not finished.

## Handoff for `growth-team`

Output ready-to-post packages under
`growth-runs/<slug>-<date>/social/posts/<date>-<slot>-<slug>/` with
`asset.png`, `caption.md`, `meta.json` (`status: READY_FOR_APPROVAL`,
`post_id`, pillar, format, files, QA result) and list the slot in
`social/schedule.csv` with exact date/time/timezone. Nothing publishes until
the client approves the exact schedule/posts.
