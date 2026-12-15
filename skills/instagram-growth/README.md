# instagram-growth

An agentic skill (Agent Skills / `SKILL.md` format) for growing any Instagram
account **organically and within Instagram's terms**: profile audit, positioning,
content pillars, Reels hooks & scripts, carousels, a sustainable posting
calendar, caption + hashtag sets, a genuine-engagement routine, and a weekly
analytics review loop.

No bots, no bought followers, no follow/unfollow churn, no engagement pods —
those break Instagram's terms and suppress reach. This skill is allergic to them.

## What it does

| Task | Output |
|---|---|
| Audit a profile | Scored checklist, the biggest leak, rewritten 3-line bio |
| Positioning | "I help [audience] get [outcome] without [pain]" sentence |
| Content plan | 3–4 pillars + 2-week calendar + sustainable weekly rhythm |
| A single post | Ranked hooks, script/slide outline, caption, hashtags, cover text |
| Flopped post | Funnel-stage diagnosis (reach → completion → saves → follows) |
| 30-day plan | Week-by-week starter sprint tuned to the user's real available time |

## Install

Drop the folder into your agent's skills directory, e.g.:

```bash
# OpenCode (global)
git clone https://github.com/codingbydefault/instagram-growth-skill.git \
  ~/.config/opencode/skills/instagram-growth

# OpenCode (per-project)
# clone into <project>/.opencode/skills/instagram-growth

# Generic Agent Skills-compatible tools (Claude Code, Codex, …)
# copy/symlink this folder into your skills path, keeping SKILL.md at its root
```

Then just ask naturally: *"Audit my Instagram — I'm a physio in Rotterdam…"*,
*"Make me a 30-day plan for my coffee roastery account"*, *"Give me a Reel
about X with caption and hashtags"*.

## Structure

```
SKILL.md                        main workflow, guardrails, quality checklist
references/
  content-formats.md            Reels / carousel / Stories specs + hook bank
  captions-hashtags.md          caption structure + hashtag set method
  calendar.md                   weekly rhythm + 2-week starter template
  analytics.md                  funnel metrics, diagnosis table, experiment log
examples/                       worked example outputs
tests/                          test prompts + evaluation rubric
```

## Guardrails built in

- Never recommends automation, buying followers, pods, or credential sharing.
- Never promises follower counts or growth timelines.
- Cadence is fitted to what the user can actually sustain.
- Regulated niches (health/finance): flags claims & disclosure rules.

## License

MIT — see `LICENSE`. By [CodedByDefault](https://github.com/codingbydefault).
