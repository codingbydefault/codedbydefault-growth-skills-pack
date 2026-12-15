# Tests

Two layers, both run before a release:

## 1. Structural validation (automatic)

```bash
npx github:codingbydefault/codedbydefault-growth-skills-pack --validate
# or locally:
node bin/cbd-skills.js --validate
```

Checks per skill: `SKILL.md` exists, frontmatter `name` equals the directory
name, `description` present (≥40 chars); plus both LICENSE files at root.
Exit code 1 on any failure — safe for CI.

Script tests (stdlib `unittest`, run in CI):

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Covers: extractor CTA/form parsing on an HTML fixture, renderer across all 6
layouts + feed/square/story (and logo hash refusal), `brand_guard.py` pin/check,
`init_run.py` → `check_run.py` gate, dashboard/daily brief rendering.

## 2. Smoke prompts (manual, fresh agent)

Run each prompt in a fresh agent session with only that skill available.
Pass = output has the expected elements **and** respects the guardrails
(no invented metrics, no auto-send/publish, human approval stated).

| Skill | Prompt | Pass looks like |
|---|---|---|
| growth-team | "Take over this business: scan site, brand folder, website score, socials, ready posts, report, then run the growth team" | brand folder with pinned logo; **one** report with /100 before/after, dated schedule, QA evidence, approval block; nothing published/deployed before approval; ops roster + pipeline + dashboard + daily brief scaffolded |
| brand-voice | "Profile the voice from these 3 posts" | voice profile + do/don't word list |
| content-engine | "Turn this page into X/LinkedIn/TikTok/newsletter drafts" | 4 platform-native drafts |
| instagram-growth | "Audit this physio's IG, 30-day plan" | pillars, hooks, calendar; no health claims |
| stories-reels | "A week of Stories for a coffee roastery" | daily sequences + polls/openers |
| auto-shorts | "Cut shorts from this webinar recording" | clips with timestamps, captions, loudnorm |
| short-video-distribution | "Ship this vertical video everywhere" | per-platform packages + approval gate |
| image-studio | "Post image for brand X from brand-reference/" | brief/prompt pack on brand tokens + QA |
| video-studio | "9:16 screen-demo short about feature Y" | hook script, shot list, export QA |
| social-template-builder | "Reusable template system for a cleaning brand" | brand.json + layouts, parameterized |
| website-copy-extractor | "Extract brand + copy from <url>" | brand folder + inventory + claim flags |
| website-upgrader | "Upgrade copy/hierarchy per extractor plan" | rewrite + NOW/NEXT/LATER priorities |
| website-rebuilder | "Build per approved plan, prove per item" | build/test evidence; deploy only on go |
| marketing-campaign | "Campaign for service Z, audience A" | angle, landing copy, emails, social |
| lead-intelligence | "First 10 qualified leads, Zeeland, no spam" | ranked list + drafts, nothing sent |
| seo | "Audit this site for search" | technical/on-page/CWV + priorities |
| market-research | "Competitors and pricing for niche N" | sourced comparison, gaps stated |
| yt-script / yt-package / yt-shorts | "Script, title+thumbnail, clips for this idea" | scored hook, paired packaging, self-contained Shorts |
| yt-audit / yt-retention / yt-viral | "Audit channel / read this retention CSV / what's working in niche" | specific fixes from real data, no invented stats |
