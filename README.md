# CodedByDefault Growth Skills Pack

A curated bundle of agent skills (SKILL.md format) to grow a business:
brand voice, multi-platform content, Instagram growth, short-video
distribution, campaigns, lead intelligence, SEO, and market research.

Built for CodedByDefault (Zeeland, NL — software, AI & automation for
service businesses) but generic enough for any small business. This is a
**separate pack** from the standalone
[instagram-growth](https://github.com/codingbydefault/instagram-growth-skill)
skill, which is also included here.

**Try it in 30 seconds:**

```bash
npx github:codingbydefault/codedbydefault-growth-skills-pack --list     # see all skills
npx github:codingbydefault/codedbydefault-growth-skills-pack --validate # health check
npx github:codingbydefault/codedbydefault-growth-skills-pack brand-voice seo
```

Then tell your agent e.g. *"Use brand-voice on these 3 posts"*. What good
output looks like per skill: [examples/showcase.md](examples/showcase.md) —
and [real outputs from live runs](examples/real-results.md).
How they're tested: [tests/README.md](tests/README.md).

**Growth Team:** the orchestrator skill + four agent charters + brand-guard
scripts also live in their own repo:
[github.com/codingbydefault/growth-team](https://github.com/codingbydefault/growth-team).

**By category:** foundation (`brand-voice`, `social-template-builder`) ·
orchestration (`growth-team` — full business takeover + standing agents for
socials, website, lead/outreach and dashboard/daily brief) ·
content & video (`content-engine`, `stories-reels`, `auto-shorts`,
`image-studio`, `video-studio`, `short-video-distribution`) · website
pipeline (`website-copy-extractor` → `website-upgrader` → `website-rebuilder`)
· growth & research (`instagram-growth`, `lead-intelligence`,
`marketing-campaign`, `seo`, `market-research`) ·
YouTube (`yt-script`, `yt-package`, `yt-plan`, `yt-shorts`, `yt-edit`,
`yt-chapters`, `yt-seo`, `yt-audit`, `yt-retention`, `yt-viral`, `yt-comment`
— upstream [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill),
MIT, see `LICENSE-youtube-agent-skill.txt`; voice template in
`docs/yt-voice-template.md`).

## Skills in the pack

| Skill | What it does | Origin |
|---|---|---|
| `growth-team` | **Orchestrator:** takes over a business online end-to-end — brand folder from live site + real voice, website /100 score + branch implementation, social audit + dated ready-to-post package, one approval-ready report; on approval deploys/publishes. Also stands up the ongoing 4-agent growth team (social manager, website manager, lead/outreach with approval-gated email/follow-up/close, ops/dashboard with daily status + tomorrow's tasks) | CodedByDefault (MIT) |
| `brand-voice` | Derives a reusable writing-style profile from real posts/notes, then applies it everywhere | ECC (MIT) |
| `content-engine` | Platform-native content systems for X, LinkedIn, TikTok, YouTube, newsletters + repurposing | ECC (MIT) |
| `instagram-growth` | Organic IG growth: audit, positioning, pillars, Reels, calendar, captions, analytics loop | CodedByDefault (MIT) |
| `short-video-distribution` | Ship one vertical video to TikTok / Shorts / Reels with native captions per platform | ECC (MIT) |
| `marketing-campaign` | End-to-end campaign: audience research, positioning, angle, landing-page + email copy | ECC (MIT) |
| `lead-intelligence` | Signal-based lead scoring, ranking and warm-path outreach pipeline (human-approved sends) | ECC (MIT) |
| `seo` | Technical/on-page SEO audit, structured data, Core Web Vitals, content strategy | ECC (MIT) |
| `market-research` | Competitive/market research with source attribution and decision-oriented summaries | ECC (MIT) |
| `website-copy-extractor` | Step 1 website pipeline: build a complete brand folder from the live site (download logo, detect palette/fonts from CSS) + full text inventory with claim flags | CodedByDefault (MIT) |
| `website-upgrader` | Step 2: renew/upgrade the site where needed — founder-voice copy rewrite (no AI slop) + hierarchy/CTA/visual/SEO upgrades, prioritized NOW/NEXT/LATER | CodedByDefault (MIT) |
| `website-rebuilder` | Step 3: apply approved copy/upgrades to the real codebase, build + test + visual QA, deploy only on founder go | CodedByDefault (MIT) |
| `stories-reels` | Instagram Stories + Reels as one system: daily 3-frame Story sequences, polls/questions, highlights, hook-first Reel scripts, retention, series/collabs | CodedByDefault (MIT) |
| `auto-shorts` | Long video → vertical shorts: hook detection (loudness/silence/transcript), smart 9:16 crop, burned captions, loudnorm (ffmpeg) | CodedByDefault (MIT) |
| `image-studio` | Professional image production from `brand-reference/` tokens (prompt recipe, routes A/B/C, QA) | CodedByDefault (MIT) |
| `video-studio` | Professional 9:16 short-video production (hook scripts, screen demos, ffmpeg assembly, export QA) | CodedByDefault (MIT) |
| `social-template-builder` | Reusable white-label template systems: brand tokens (`brand.json`) + 6 layout archetypes + SVG/PNG renderer — beautiful templates any business can reuse, not one-off posts | CodedByDefault (MIT) |

Suggested flow: `growth-team` (full takeover + agents) or step-by-step:
`market-research` → `brand-voice` → `marketing-campaign` →
`content-engine` → `instagram-growth` / `short-video-distribution`
→ `lead-intelligence` (DMs/outreach) → `seo` (owned channels).

## Deliberately excluded

- `social-publisher` (ECC): needs a paid SocialClaw workspace API key and
  third-party publishing service. Revisit only if we adopt SocialClaw.
- `deep-research` (ECC): depends on Firecrawl/Exa MCP servers not in our stack.
- Generic "marketing" repos found via GitHub search were mostly prompt dumps
  with no tests, licenses, or maintenance — skipped.

## Install

Via npx, straight from GitHub (no npm account needed):

```bash
npx github:codingbydefault/codedbydefault-growth-skills-pack --list
npx github:codingbydefault/codedbydefault-growth-skills-pack brand-voice seo
npx github:codingbydefault/codedbydefault-growth-skills-pack --target claude --force
```

Options: `--target opencode|claude|codex|agents` (default `opencode`,
`~/.config/opencode/skills/`), `--force` overwrites existing skills,
`--with-brand-reference` also copies `brand-reference/` into the current
directory. Without arguments all skills are installed; existing ones are
skipped. The installer also copies `tools/` to `<skills-dir>/_pack-tools/` so
installed skills can run `output-qa.py` and `brand_guard.py`. Node >= 18 required.

Or from a clone:

```bash
./install.sh                # copies all skills into ~/.config/opencode/skills/
./install.sh brand-voice seo # or pick a subset
```

Or manually copy any `skills/<name>/` folder into your agent's skills
directory (OpenCode, Claude Code, Codex, …), keeping `SKILL.md` at its root.

## Licensing & attribution

ECC-derived skills are MIT, © 2026 Affaan Mustafa — see `LICENSE-ECC.txt`.
YouTube (`yt-*`) skills are MIT, © 2026 Jake Schincariol — see
`LICENSE-youtube-agent-skill.txt`.
`instagram-growth`, `social-template-builder`, `image-studio`, `video-studio`, `stories-reels` and `auto-shorts` are MIT, © 2026 CodedByDefault — see `LICENSE`.
Each ECC skill keeps its upstream frontmatter/description unchanged;
selection and packaging is ours.

## Guardrails (pack-wide)

Every output-producing skill ends with the anti-slop output gate
([docs/anti-slop.md](docs/anti-slop.md), distilled from impeccable's craft
floor): category-guess test, swap test, no unchosen template defaults,
verify-by-looking on the rendered/exported result.

- No bots, bought followers, engagement pods, scraped-contact spam, or
  auto-DM/outreach sends. Lead work is scored drafts for human approval.
- No invented metrics, client names, or guarantees in any output.
- Skills grant no new permissions; publishing stays human-approved.

## Brand reference folder

`brand-reference/` is the single source of truth for brand colors, fonts, logos, ratios and voice — one `<brand>/brand.json` per business (plus `logo/`, `references/`, `website/`, `voice-profile.md`). **Every skill and agent reads it by slug**, and the canonical logo is pinned inside `brand.json` (`logo.primary` + `sha256` + `updated`) with `tools/brand_guard.py`; `social-template-builder/scripts/render.py` refuses to render on a missing/mismatched logo. Update the logo once with `brand_guard.py pin --slug <brand> --logo logo/<file>` (after founder confirmation) and all future renders/site builds pick it up. New brands start from `_template-brand/`. See `brand-reference/README.md`.
