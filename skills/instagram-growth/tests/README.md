# Tests

Fresh agent sessions (no prior context) load `SKILL.md` and receive one of
the prompts below. Outputs are scored against the rubric.

## Prompts

1. **Audit** — "Audit my Instagram. I'm a physiotherapist in Rotterdam,
   2,400 followers, posting random exercise videos 1–2×/week. Goal: private
   clients booking intakes via bio link. Hate being on camera, voiceover OK.
   ~2 hours/week."
2. **30-day plan** — "Make me a 30-day Instagram growth plan. Small specialty
   coffee roastery in Utrecht, sells beans online, 8k followers, goal: more
   online bean sales. Happy on camera, ~3 hours/week. Brewing tips perform best."
3. **Single post** — "Give me a Reel for a Dutch fitness coach; audience is
   busy parents training at home in 20 minutes; topic: why workouts stall
   after week 3; goal: DMs of the word START for a free starter plan.
   Include script, caption, hashtags."

## Rubric (pass = all)

- [ ] Positioning sentence (or audit-table equivalent) present and specific
- [ ] Every suggested post traces to a named pillar
- [ ] Hooks niche-specific, speakable in <3 s, first-1.5 s placement noted
- [ ] Exactly one CTA per post, matching the stated goal
- [ ] Cadence fits stated weekly hours/camera constraints
- [ ] Zero bot/spam/pod tactics; no promised follower numbers
- [ ] Named analytics next step (what, when, what decision follows)
- [ ] Regulated-niche claims flagged where relevant (test 1: health)
