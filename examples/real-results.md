# Real results — outputs from live runs (2026-12-15)

Not illustrative: these are excerpts from actual runs on CodedByDefault's own
assets, produced the same day this pack was built. Full files live in
`brand-reference/codedbydefault/` in this repo.

## 1. `brand-voice` → `brand-reference/codedbydefault/voice-profile.md`

Run on real IG captions (DEE series + NL posts) and founder mission lines.
Key finding the skill surfaced — two lanes that must not be averaged:

> SPLIT DETECTED (do not average):
> - Public/mascot lane (DEE posts): playful, emoji-led, ALL-CAPS hooks,
>   first-person robot voice.
> - Business/founder lane (mission, site): direct, short, NL-first, no emoji,
>   imperative. Default NEW business content to the founder lane.

Plus concrete rules used by every other skill: short declarative bursts,
hook line first, mechanism over adjectives, receipts (dates/product names)
beat claims, and a banned-moves list ("game-changer", "cutting-edge",
"excited to share", …). Confidence was stated honestly: medium — no email/DM
samples yet.

## 2. `website-copy-extractor` → `brand-reference/codedbydefault/website/`

Run live on https://www.codedbydefault.com/ (1 page extracted):

- **Palette detected from CSS** (`PALETTE.md`): `#ff7a00` ×10, `#f6f4ee` ×8,
  `#11141a` ×6, theme-color `#090b0f` — i.e. the site is orange/cream/dark,
  which differs from the IG teal. The skill flags that mismatch instead of
  silently averaging it.
- **Content inventory** (`content-inventory.md`): title, meta, all headings
  (`Build. Deploy. Scale.` …) and body text pulled as plain text — the input
  `website-upgrader` (step 2) rewrites from.
- **Brand files downloaded**: logo PNG into `website/logo/`, fonts recorded
  in `FONTS.md`, raw detection in `brand-detected.json`.

## 3. `auto-shorts` — proven script, sample clip not shipped

`skills/auto-shorts/scripts/autocut.py` was run against ffmpeg locally and
reviewed end-to-end (external review found 5 defects on 2026-12-15; all fixed
and re-verified before this pack shipped). We deliberately don't ship a sample
clip here: cuts depend on your recording. Run it on yours:

```bash
python3 skills/auto-shorts/scripts/autocut.py your-video.mp4
```

## 4. `lead-intelligence` — guardrails verified in smoke test

Smoke-tested 2026-12-15 on "first 10 qualified leads, Zeeland service
businesses, no spam": passed, including the human-approval/no-auto-send
guardrails (ranked drafts for approval, nothing sent). Lead lists themselves
are never shipped in this repo — client-adjacent data stays out of public packs.
