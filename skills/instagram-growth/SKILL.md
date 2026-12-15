---
name: instagram-growth
description: Grow any Instagram account organically with a positioning audit, content pillars, Reels hooks/scripts, a posting calendar, caption + hashtag sets, a genuine-engagement routine, and a weekly analytics review loop. Use when asked to grow, audit, plan content for, or revive an Instagram account (personal brand, creator, local business, or brand).
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Instagram Growth

Grow an Instagram account the legitimate way: clear positioning, content people
save/share, consistent posting, genuine engagement, and a weekly numbers loop.
No bots, no bought followers, no follow/unfollow churn, no engagement pods —
those violate Instagram's terms, get accounts shadow-limited, and destroy trust.

## When to Use

- "Grow my Instagram" / "grow this account"
- "Audit my profile / why am I stuck at X followers?"
- "Make me a content plan / calendar for Instagram"
- "Give me Reels ideas / hooks / scripts for my niche"
- "Write captions and hashtags for this post"
- "Why did this Reel flop? What do I fix?"

## Inputs to Ask For (if not given)

Ask only what's missing; never stall on all of them:

1. Niche + who the account is for (one specific audience)
2. The goal: followers, clients/leads, sales, community — pick one primary
3. Current state: followers, posting frequency, best/worst recent posts
4. What the person can actually produce: face on camera? time per week? budget?
5. Link in bio / what a visitor should do next (book, buy, DM a keyword)

## Guardrails (non-negotiable)

- **Brand folder first:** read tokens, canonical logo (`brand.json` → `logo.primary`
  pinned by `brand_guard.py`) and `voice-profile.md` from
  `brand-reference/<slug>/`; never borrow another brand's logo/colors. Run
  `brand_guard.py check --slug <slug>` before rendering assets.
- Never recommend: bots, auto-follow/unfollow, auto-DM scraping, bought
  followers/likes, engagement pods, or password/API-token sharing.
- Never promise follower counts or timelines ("10k in 30 days"). Give ranges
  tied to posting volume and niche competitiveness.
- No medical, financial, or legal claims in hooks/captions unless the user is
  qualified and the claim is substantiated — tone them down, don't amplify.
- Don't copy competitors' content verbatim; study *why* it worked, remake it
  in the user's voice.
- If the account sells something regulated (health, finance, alcohol, etc.),
  flag disclosure rules (#ad, before/after rules) before drafting.

## Workflow

### 1. Audit the profile (3 minutes, brutal)

Score each 0–2 and name the single biggest leak before suggesting tactics:

| Check | Question |
|---|---|
| Handle + name field | Searchable keywords in the name field, not just a brand name? |
| Bio line 1 | Who it's for + what they get, in plain words? |
| Bio line 2 | Proof (clients, years, results, media)? |
| Bio line 3 | One clear CTA matching the link? |
| Photo/highlights | Recognizable at thumbnail size? Highlights = story proof, not filler? |
| Last 9 grid | Can a stranger tell the niche in 5 seconds? Is the last Reel pinned-worthy? |
| Pinned posts | Best proof / best content / "start here" pinned? |

Output: the audit table + the one fix that matters most. Fix the profile
before driving traffic to it.

### 2. Positioning sentence

Force this format: **"I help [specific audience] get [specific outcome]
without [specific pain they hate]."** Everything (bio, pillars, hooks) must
trace back to it. If the user can't fill it in, that's the first deliverable.

### 3. Content pillars (3–4, max)

Each pillar: name, the viewer's problem it solves, 3 example post angles,
target format. Good default mix:

- **Teach** (saves) — 40%: mistakes, frameworks, "stop doing X"
- **Prove** (shares/trust) — 30%: process, before/after, behind the scenes
- **Connect** (comments/follows) — 20%: opinions, stories, hot takes in-niche
- **Convert** (DMs/sales) — 10%: offer walkthrough, FAQ, objection handling

### 4. Reels first (discovery), carousels second (saves)

- Hooks: open in the first 1.5 s with a spoken + on-screen hook. Patterns
  that work across niches: "Stop doing X if you Y", "3 mistakes killing
  your Z", "Nobody tells you this about…", "I tried [thing] for 30 days",
  specific numbers over vague claims.
- Script structure: Hook (0–2 s) → payoff promise → 3 beats max → loop or CTA.
  One idea per Reel. Captions burned in. Post the *useful* version, not a teaser.
- Carousels: one saveable idea, slide 1 = the whole payoff stated plainly,
  5–9 slides, last slide = CTA (save / follow / DM keyword).
- Stories daily-ish: polls, questions, behind-the-scenes — they feed the
  algorithm's relationship signals and give DM openers. Details:
  `references/content-formats.md`.

### 5. Calendar (the deliverable people actually post from)

Weekly minimum viable cadence (adjust to what they'll really do — a kept
3×/week beats an abandoned daily plan):

- 3–4 Reels, 1–2 carousels, Stories on posting days, 15 min/day engagement.

Build a 2-week starter calendar as a table: day, pillar, format, hook/angle,
CTA. Then a repeating weekly template. Full template: `references/calendar.md`.

### 6. Captions + hashtags

- Line 1 earns the read. Then: value → one micro-story or example → CTA
  (one action only: save, share to one person, or DM a keyword).
- Hashtags: 8–15, mixed sizes (niche-specific small ones beat #love-style
  giants), placed in caption end or first comment — say which. Rotate sets
  per pillar; keep 3 ready-made sets. Details: `references/captions-hashtags.md`.
- Alt text + cover frame text for every post (accessibility + grid clarity).

### 7. Genuine engagement routine (15 min/day, manual)

- Reply to every comment/DM promptly, with a question back.
- Engage meaningfully (real comments, not "🔥") with 10–15 accounts in-niche
  and slightly larger — before and after posting.
- Repost audience questions/shares to Stories. DM every new follower a
  human welcome with one question (no pitch script, no automation).

### 8. Weekly analytics loop (30 min, Sunday-ish)

Review Instagram Insights per post: reach, watch time / completion, saves,
shares, profile taps, follows. Diagnose by funnel stage:

- Low reach → hook/cover/topic problem → remake angle, keep pillar.
- Good reach, low follows → profile/CTA problem → fix bio/pinned post.
- Good saves, low shares → too "homework-y" → add a relatable, sendable angle.
- Everything flat 4+ weeks → positioning problem → back to step 2.

Double down on the top 20% formats; kill bottom formats after 3 tries.
Record decisions in a simple log (date, post, metric, lesson). Template:
`references/analytics.md`.

### 9. 30-day starter sprint (when asked for a plan)

Week 1: fix profile + positioning + film 6 Reels from "teach" pillar.
Week 2: post 4 Reels + 2 carousels, daily engagement routine starts.
Week 3: double down on best hook pattern; first carousel series; collab post
with a peer account (same audience, non-competitor).
Week 4: review analytics table, cut losers, plan month 2 pillars by data.

## Output Formats

- Audit → scored table + biggest leak + rewritten bio (3 lines).
- Plan → positioning sentence, pillars table, 2-week calendar table,
  caption/hashtag sets, weekly routine checklist.
- Single post → hook options (3, ranked), script or slide outline, caption,
  hashtags, cover text, posting note (best time rationale).

## Quality Checklist

- [ ] Positioning sentence present and specific
- [ ] Bio rewrite included when profile was in scope
- [ ] Every suggested post traces to a pillar
- [ ] Hooks are spoken-able in <3 s and niche-specific (no generic filler)
- [ ] One CTA per post; CTA matches the bio link goal
- [ ] Cadence matches what the user said they can sustain
- [ ] Zero bot/spam/pod tactics; no promised follower numbers
- [ ] Analytics next step named (what to check, when, what decision follows)

## Common Failures to Call Out

- Posting random content with no pillar → feels like a diary, grows nothing.
- All "convert" content → audience never grows to convert.
- Copying a viral format without the niche payoff.
- Judging a Reel at 1 hour; early watch-time still settling.
- Buying followers: reach math breaks (followers who never engage suppress
  distribution) — say this plainly when asked.

## References

- `references/content-formats.md` — Reels/carousel/Stories specs + hook bank
- `references/captions-hashtags.md` — caption structure + hashtag set method
- `references/calendar.md` — weekly template + 2-week starter calendar
- `references/analytics.md` — metrics, diagnosis table, experiment log

## Related Skills

- `yt-script`, `yt-shorts` (same creator, other platforms)
- `stories-reels`, `social-template-builder`, `brand-voice` (content + on-brand assets)
- `growth-team` (full takeover orchestration + standing social manager)
- `dashboard-builder` (if they later want growth tracked as a dashboard)

## Handoff for `growth-team`

During a takeover, write `social/audit.md` (0–14 audit table + biggest leak) and
`social/strategy.md` (positioning sentence, pillars, cadence matching capacity),
then a dated `social/schedule.csv` and per-post folders under
`social/posts/<date>-<slot>-<slug>/` with rendered asset, `caption.md` and
`meta.json` (`status: READY_FOR_APPROVAL`). All media goes through
`output-qa.py` and `brand_guard.py check`; nothing posts/schedules before
explicit approval of the exact schedule.

## Anti-slop output gate

Before shipping output, run the pack-wide gate in `docs/anti-slop.md`:
(1) category-guess test — if tone/aesthetic is obvious from the niche alone,
rework; (2) swap test — if it would fit a competitor unchanged, lead with the
one uniquely true receipt instead; (3) no unchosen template defaults (icon-card
grids, hero metrics, eyebrow kickers, gradient text, emoji-as-icons); then
verify by looking at the rendered/exported result at shipping size. Brand
tokens/voice profile in `brand-reference/` win over this gate; factual copy
is never replaced and claims never added without asking.
