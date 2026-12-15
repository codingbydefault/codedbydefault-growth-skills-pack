---
name: website-rebuilder
description: Step 3 of the website pipeline — build and test the application exactly as specified by website-upgrader's approved upgrade plan (copy, hierarchy, CTA, visuals, meta), then build, run tests, and visually QA with per-item evidence. Use after website-upgrader delivers the plan.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Website Rebuilder (step 3: build + test exactly what step 2 specified)

Step 3 of the pipeline. Inputs: `copy-v2.md` + `upgrade-plan.md` +
`scorecard-before.md`, `content-inventory.json`, brand tokens + canonical logo
from `brand-reference/<brand>/` (`tools/brand_guard.py check --slug <brand>`
first), template layouts from `social-template-builder` where visuals are
needed. **Implement on a branch/local preview; live deploy/publishing only
after explicit approval of that branch/commit.** No invented claims: this
skill applies the plan item-by-item, it doesn't rewrite or decide copy.


## Contract with step 2 (website-upgrader)
This skill has **no editorial mandate**. It implements the upgrade plan
item-by-item (NOW + NEXT; LATER only if explicitly pulled in), on a branch or
local preview before sign-off. Every plan item gets an acceptance line in the
delivery report:
`UPGRADE-01 hero copy → applied in <file/component> → build ✓ → screenshot ✓`.
If the plan asks for something the codebase can't do cleanly, stop and
report the blocker with options — don't improvise a different design/copy.

## Definition of done (step 3)
- [ ] Every NOW/NEXT upgrade item implemented and mapped to files changed
- [ ] Build passes (project gates verbatim in report); failures from our
      changes fixed, pre-existing failures evidenced (stash-compare)
- [ ] Test suite green or pre-existing failures documented with proof
- [ ] Preview checked: all changed pages, mobile 375px, links/CTAs/forms
- [ ] Visual QA screenshots per changed section vs brand tokens/design rules
- [ ] No placeholder text, no unverified claims introduced during build
- [ ] Deploy only on explicit founder go; rollback = revert the branch/commit

## Workflow

1. **Map the plan to code** — each NOW/NEXT upgrade item → codebase
   route/component. Note where each rewritten block lands (hero, sections,
   meta, CTA hrefs). Flag missing routes/assets (logo files, images from
   the step-1 brand folder) instead of inventing them.
2. **Apply surgically** — replace text nodes/strings only; keep component
   structure, routing, analytics, and SEO tags (update title/meta per v2).
   Use template renderer for any new visual cards/covers (brand tokens).
3. **Build** — run the project's own gates, e.g.:
   `npm run build && npm run typecheck && npm test` (Next.js), or the
   repo's documented equivalent. Fix only errors caused by our changes.
4. **Test** — local preview; check every changed page renders, links/CTAs
   resolve, forms work, mobile viewport (375px) has no overflow, headings
   hierarchy sane. Screenshot hero + each changed section.
5. **Visual QA** — screenshot vs `social-template-builder` design rules:
   contrast, spacing rhythm, logo safe area, no placeholder text anywhere.
6. **Report** — `delivery-report.md`: diff summary (files changed), per-item
   mapping + evidence, build/test results verbatim, screenshots list, remaining
   open items (unverified claims, assumptions, missing assets), and
   `scorecard-after.md` (same rubric, evidence per changed category).
   Branch/commit + rollback recorded. Deploy only on explicit founder/client go.

## Definition of done (implementation side)
- [ ] All implemented NOW/NEXT items mapped to files in `delivery-report.md`
- [ ] Build + tests + screenshots (desktop + 375px) attached
- [ ] `output-qa.py` PASS on changed copy/HTML + inspected renders
- [ ] `brand_guard.py check --slug <brand>` PASS (canonical logo/colors used)
- [ ] `scorecard-after.md` with before → after per changed category
- [ ] Live deploy/verify only after recorded approval (approval text/date)

## Brand folder (single source of truth)
All brand tokens, voice and the canonical logo come from
`brand-reference/<brand>/`; run `tools/brand_guard.py check --slug <brand>`
before building. Never hard-code/borrow another brand's logo or colors; update
brand tokens centrally in `brand.json` (with founder confirmation), not inside
components.

## Guardrails
- Work on a branch/copy first when the repo is client work; never rewrite
  prod code sight-unseen for a client without their repo conventions.
- Don't "improve" unrelated code. Scope = copy + the visuals it needs.
- Secrets/.env untouched. Analytics/consent snippets preserved.
- If build fails on pre-existing issues, report them as pre-existing with
  evidence (git stash comparison), don't silently fix the whole repo.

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
