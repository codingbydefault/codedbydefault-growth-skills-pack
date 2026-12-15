---
name: website-rebuilder
description: Apply approved rewritten copy + brand templates to a real website codebase, then build, test, and visually QA the result before deploy. Use as step 3 of the website pipeline (extractor → copywriter → rebuilder).
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Website Rebuilder (apply → build → test → look)

Step 3 of the pipeline. Inputs: approved `copy-v2.md`, `content-inventory.json`,
brand tokens (`brand-reference/<brand>/brand.json`), template layouts from
`social-template-builder` where visuals are needed. **No copy ships without
founder approval of the v2 text** — this skill applies, it doesn't decide.

## Workflow

1. **Map** — inventory page → codebase route/component list. Note where each
   rewritten block lands (hero, sections, meta, CTA hrefs). Flag missing
   routes/assets (logo files, images) instead of inventing them.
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
6. **Report** — diff summary (files changed), build/test results verbatim,
   screenshots list, remaining open items (unverified claims, missing assets).
   Deploy only on explicit founder go.

## Guardrails
- Work on a branch/copy first when the repo is client work; never rewrite
  prod code sight-unseen for a client without their repo conventions.
- Don't "improve" unrelated code. Scope = copy + the visuals it needs.
- Secrets/.env untouched. Analytics/consent snippets preserved.
- If build fails on pre-existing issues, report them as pre-existing with
  evidence (git stash comparison), don't silently fix the whole repo.
