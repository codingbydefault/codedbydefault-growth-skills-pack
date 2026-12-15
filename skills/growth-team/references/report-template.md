# Growth takeover — {{BRAND}} — {{DATE}}

**Run:** `{{RUN_DIR}}` · **Website:** {{URL}} · **Status:** awaiting-approval
**Approval owner:** {{APPROVAL_CONTACT}} · **Report generated:** {{DATE}}

> Everything below marked **IMPLEMENTED** is already built, rendered and QA'd
> on a branch/local preview or ready-to-post folder. Nothing is deployed or
> published until the approval block in §7 is signed.

## 0. Approval summary (what you are approving)

| Item | What happens on yes | Evidence |
|---|---|---|
| **A1 Website** | Deploy implemented website changes (`<branch/commit>`) to production | §3, `website/delivery-report.md` |
| **A2 Social** | Schedule/publish `<N>` ready posts starting `<date>` (see `social/schedule.csv`) | §4, `social/posts/*` |
| **A3 Other** | `<optional decision>` | — |

**One question:** Do you approve A1 and A2 as specified, or list changes?

## 1. Snapshot & scores

| Area | Before | After | Change | Evidence |
|---|---|---|---|---|
| Website score (/100) | `<score>` | `<score>` | `<+n>` | `website/scorecard-before.md` / `-after.md` |
| Instagram audit (/14) | `<score>` | `<score>` | `<+n>` | `social/audit.md` |
| Website build/tests | `<pre-existing state>` | `<result>` | — | `website/delivery-report.md` |
| Output QA | — | `<N> files PASS / <M> fails fixed` | — | `qa/qa-results.txt` |

**Top 3 findings / leaks fixed:**
1. ...
2. ...
3. ...

## 2. Brand folder (takeover)

- **Brand folder (takeover) — single source of truth**
  - Canonical path: `brand-reference/<slug>/`; every agent reads it by slug.
  - `brand.json` tokens: palette `<...>` · fonts `<...>` · logo `<primary/sha256/date>`
  - `logo/` canonical files · `references/` approved examples
  - `voice-profile.md` sources used: `<source list / "none: asked founder">`
  - `website/` — `PALETTE.md`, `FONTS.md`, `content-inventory.md/.json`, `brand-detected.json`
  - Logo check: `brand_guard.py check` → PASS / FAIL (hash `<sha256>`, updated `<date>`)
  - Discrepancies surfaced: `<site palette vs social palette, logo variant choice, NL/EN split, missing assets>`
  - Extraction status: `complete` / `PARTIAL — <reason>`

## 3. Website — implemented upgrades

### Implemented (on branch/local preview, not deployed)
| Item | Upgrade | Where (file/component) | Evidence |
|---|---|---|---|
| NOW-1 | ... | `...` | build ✓ · test ✓ · screenshot `...` |
| ... | ... | ... | ... |

### Not applied / open
- `<NEXT/LATER item>` — `<reason>` — `<what is needed>`
- If repo was unavailable: `NOT_APPLIED — no repo access; copy-v2 + plan are patch-ready`

### Build / test output (verbatim)
```text
<commands + result>
```

### Deploy plan on approval (A1)
- Branch/commit: `<...>` · Rollback: `<...>`
- Steps: `<commands or owner handoff>` · Verify: `<live URL checks>`

## 4. Socials — growth plan + ready-to-post calendar

**Positioning:** `<one sentence>`
**Pillars & cadence:** `<pillars + posts/week, aligned to <hours>/week>`

### Schedule (`social/schedule.csv`)
| Date | Time (TZ) | Channel | Format | Pillar | Hook / angle | Asset | Caption | Status |
|---|---|---|---|---|---|---|---|---|
| YYYY-MM-DD | HH:MM CET | Instagram | Reel | Teach | ... | `social/posts/.../asset.png` | `.../caption.md` | READY_FOR_APPROVAL |

### Post package inventory
- Total ready posts: `<N>` · assets QA'd: `<N> PASS`
- Formats/sizes: feed 4:5 1080×1350 · story/reel 9:16 1080×1920 · other `<...>`
- Partial assets (if any): `<post_id + reason + needed input>`
- Reusable templates: `social/templates/` (`<files>`)

### Publishing path after approval (A2)
- Connected publisher/API: `<none — manual upload sheet at handoff/upload-sheet.md>` / `<tool>`
- Exact approval scope: `<N posts, dates, platforms, privacy/disclosures>`
- Verify after posting: `<returned links/status check>`

## 5. QA evidence

- `qa/qa-results.txt` — `<summary: every file + PASS/FAIL; fails fixed + re-run>`
- Rendered media inspected by eye: `<paths / what was checked>`
- Website screenshots: `website/screenshots/` — desktop + 375px mobile
- Claim audit: `<unverified claims removed/asked, none invented>`

## 6. Open questions & assumptions

| # | Question | Recommended default | Status |
|---|---|---|---|
| Q1 | ... | ... | ASSUMPTION / open |

## 7. Approval block

Reply with the item numbers you approve (or changes):

```text
[ ] A1 Website deploy — branch/commit <...>
[ ] A2 Social schedule/publish — <N> posts from <date>
[ ] A3 ...

Approved by: ____________________   Date/time: ____________________
```

On approval: record verbatim in `run.json`, execute §3 deploy plan / §4
publishing path, verify live URLs/links, update this report + `run.json` to
`delivered`. On changes: list them and loop Phase 3/4; keep this run.

## 8. Standing growth team (after approval / ongoing)

| Role | Mode / schedule | Status | Owner dashboard / brief |
|---|---|---|---|
| Social media manager | `<manual / scheduled>` | `<ready / needs setup>` | `growth-ops/<slug>/social/schedule.csv` |
| Website manager | `<manual / scheduled>` | `<ready / needs setup>` | `growth-ops/<slug>/website/health.md` |
| Lead & outreach agent | `<manual / scheduled>` | `<ready / needs setup>` | `growth-ops/<slug>/pipeline.csv` (approval-gated sends) |
| Ops & dashboard agent | `<manual / scheduled>` | `<ready / needs setup>` | `daily/YYYY-MM-DD.md` + `dashboard.html/.md` |

- Daily brief: `growth-ops/<slug>/daily/YYYY-MM-DD.md` (status + tasks for tomorrow)
- Notification channel: `<connected channel + verified job / not configured>`
- Lead flow guardrails: approval per outreach batch/send; opt-outs permanent;
  proposals only from confirmed scope/prices; no auto-send/sign/charge.

## 9. On-approval delivery checklist

- [ ] Approval text + approver + timestamp stored in `run.json`
- [ ] Website deployed (if A1) and live URL verified; else remains branch/local
- [ ] Socials published/scheduled (if A2) and platform/tool status verified; links logged
- [ ] Standing ops workspace (`growth-ops/<slug>/`) active; daily brief job verified or marked manual
- [ ] `report.md` + `run.json` updated; `check_run.py --require-approval` passes
