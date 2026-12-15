# Website scorecard (before / after)

Used by `website-upgrader`, `website-rebuilder` and `growth-team`.
Score from **evidence in the inventory, rendered site or browser check** — not
from assumptions. If a page cannot be rendered or measured, write `N/A — reason`
instead of a made-up score.

## Scoring (10 categories × 0–10 = **/100**)

Each category: **0** = absent/broken, **5** = present but weak/inconsistent,
**10** = clear, specific and evidenced. Use whole numbers; half points allowed.

| # | Category | What earns points | Evidence source |
|---|---|---|---|
| 1 | Audience & positioning | First screen names who it is for and the outcome; offer is specific | inventory hero text, screenshot |
| 2 | Hero / 5-second test | A stranger can say what this is and what to do next after 5s | screenshot + copy read |
| 3 | Copy & voice | Concrete mechanisms/receipts, matches `voice-profile.md`, no AI slop | inventory + copy-v2 |
| 4 | Hierarchy & UX | Section order follows decision flow; headings scannable; no duplicate blocks | page outline, mobile screenshot |
| 5 | CTA path | One primary action per section; every CTA resolves to a real form/mailto/destination | browser check of href/form action |
| 6 | Trust & proof honesty | Real, verifiable proof; status/claims honestly labelled; no invented numbers | inventory claim flags |
| 7 | Visual & brand consistency | Consistent tokens, contrast ≥4.5:1 body / 3:1 large text, no template slop | screenshots, contrast check |
| 8 | SEO: titles, meta, headings | Unique title ≤60, meta ≤160, one H1, logical H2/H3, language set | page source |
| 9 | Technical SEO & discoverability | crawlable, canonical, sitemap/robots, structured data where true, internal links | `seo` audit |
| 10 | Performance, mobile & accessibility | LCP <2.5s, INP <200ms, CLS <0.1 (or measured proxy), 375px no overflow, alt text/forms labelled | Lighthouse/test notes, mobile screenshot |

**Total = sum of the 10 scores (max 100).** Consistent score differences:
>10 points = meaningful improvement; <5 points = noise, explain why.

## Output shape (`scorecard-before.md` / `scorecard-after.md`)

```md
# Website scorecard — <brand> — <before|after> — <date>
URL: <url> · Evidence: <inventory/screenshots/Lighthouse/seo audit>

| # | Category | Score /10 | Finding / evidence |
|---|----------|-----------|-------------------|
| 1 | Audience & positioning | 4 | H1 says "Build. Deploy. Scale." — no audience named |
| ... | ... | ... | ... |
| **Total** | | **<sum>/100** | |

## Top 3 leaks (fix first)
1. ... (evidence)
2. ...
3. ...

## Changes since previous score
- <category>: <old> → <new> — <what changed + file/commit/screenshot>
```

## Rules

- **Before** is scored from the untouched site at takeover.
- **After** is scored only after `website-rebuilder` has built, tested and
  screenshotted the implemented changes; cite the evidence per changed category.
- Unverified claims must **never** raise the score; fixing an overclaim raises
  Trust & proof honesty.
- A missing/inaccessible site is `N/A` with the reason in the report — not 0
  and not a guess.
- Deploy does not change the score; approved local/preview implementation does.
