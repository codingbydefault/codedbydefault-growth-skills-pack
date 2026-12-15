---
name: website-upgrader
description: Rewrite website copy from a content inventory into a sharper, smoother, human voice — using the brand's voice profile, concrete mechanisms and receipts instead of adjectives. No AI slop. Use after website-copy-extractor, for homepage/landing/service page rewrites.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Website Copywriter (no AI slop)

Step 2 of the website pipeline: renew and upgrade the site where needed — copy plus hierarchy, CTA flow, visuals and meta, prioritized NOW/NEXT/LATER. Input: `content-inventory.json` from
`website-copy-extractor` + the brand's `voice-profile.md`. Output: rewritten copy per page (same true things, better said) + prioritized upgrade plan, each item traced to inventory evidence, plus a diff note per change. **Nothing unverified gets upgraded into
a claim.** Unverified inputs become questions for the founder, not copy.

## Upgrade passes (in order)
1. **Positioning pass** — first screen: who, pain, next step. Missing = item #1.
2. **Copy pass** — no-AI-slop rewrite bar below.
3. **Hierarchy/UX pass** — heading/section order by decision flow; one primary CTA per section; cut duplicates the inventory shows.
4. **Visual pass** — direction per section from brand tokens + `social-template-builder`; flag stock-looking imagery. Structural web design via `hallmark`/`impeccable`.
5. **SEO/meta pass** — titles/descriptions, heading sanity, CTA destinations resolve.
6. **Prioritize** — NOW (copy/heading/CTA, zero-risk) / NEXT (sections, visuals) / LATER (new pages, motion). Rebuilder applies NOW+NEXT after founder approval.

## The rewrite bar (copy pass) (all must hold)

1. **Mechanism over adjectives.** Replace "powerful/seamless/innovative"
   with what it does, in what order, with what tool/restraint.
2. **Receipts or silence.** Numbers, dates, names only when sourced from
   the inventory (marked VERIFIED) or founder-confirmed in this session.
3. **Short declarative rhythm.** One idea per sentence. Fragments allowed
   for punch (brand voice profile governs; founder lane = direct, NL/EN
   per brand, no emoji hooks on service pages).
4. **Specific audience + outcome in the first screen.** Who + what pain +
   what happens next, above the fold wording, no "welcome to" preamble.
5. **One primary CTA per section**, imperative, concrete
   ("Plan a workflow audit", not "Learn more").
6. **Read-aloud test.** Every headline must be sayable in one breath by a
   human who sells this. If it sounds like a generated paragraph, rewrite.

## Hard bans (delete on sight)

"Excited to share" · "game-changer" · "cutting-edge" · "in today's rapidly
evolving landscape" · "not X, just Y" · "no fluff" · "unlock/leverage/
supercharge" verb-soup · triadic adjective stacks ("fast, reliable and
scalable") · fake-curiosity hooks ("You won't believe…") · engagement-bait
questions · invented metrics/testimonials/logos.

## Workflow

1. Load inventory + voice profile. List UNVERIFIED claims → founder questions
   (max 5, batched). Don't write around them silently.
2. Per page: keep structure that works, rewrite headline → subhead → body
   → CTA in that order. Preserve SEO-critical keywords from the original
   title/meta where honest.
3. Deliver `copy-v2.md`: per page, BEFORE (quoted) / AFTER (new) / WHY
   (one line). Founder approves before `website-rebuilder` touches code.
4. Meta title/description rewritten too (≤60 / ≤160 chars, one keyword).

## Output example shape

```md
## Homepage — hero
BEFORE: "Welcome to CodedByDefault, your partner for innovative digital solutions."
AFTER:  "Software and automation for service businesses.
         We connect your quotes, planning and invoices — so evenings stay evenings."
WHY: names audience + mechanism + outcome; drops "partner/innovative".
```

## Guardrails
Same facts, better said. Never upgrade a claim's strength ("some clients"
≠ "trusted by hundreds"). Legal/finance/health wording flagged, not copied
blindly. If the original is already excellent, say so and touch only what's
broken — rewriting for sport is also slop.

## Anti-slop output gate

Before shipping output, run the pack-wide gate in `docs/anti-slop.md`:
(1) category-guess test — if tone/aesthetic is obvious from the niche alone,
rework; (2) swap test — if it would fit a competitor unchanged, lead with the
one uniquely true receipt instead; (3) no unchosen template defaults (icon-card
grids, hero metrics, eyebrow kickers, gradient text, emoji-as-icons); then
verify by looking at the rendered/exported result at shipping size. Brand
tokens/voice profile in `brand-reference/` win over this gate; factual copy
is never replaced and claims never added without asking.
