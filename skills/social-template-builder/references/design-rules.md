# Design rules (template systems)

## Type scale (1080×1350)
- Kicker: 34px bold, letter-spacing 6, accent color, uppercase
- Headline: 104px black weight, shrink-to-fit ≤920px line width, line-height 1.18
- Subline: 44px regular, muted color
- Footer: handle + logo lockup 36px bold, muted
- CTA chip: 40px bold on accent pill, dark text (#06231e on bright accent)

## Spacing / grid
- Page margin 80px; top rule at y=150; footer rule at y=1180
- Headline block y=300→~700; content zones y=700–1040; keep CTA ≥120px above footer rule
- Glow circles bleed off-canvas (top-right, bottom-left), never behind headline center

## Contrast (check, don't eyeball)
- Headline vs bg: ≥7:1 (white on near-black ≈ 15:1 ✓)
- Muted body on dark: verify ≥4.5:1; if your accent is light (amber/blue),
  darken muted or lighten text — never ship low-contrast muted gray.

## Crops
- 4:5 primary. 1:1: center-crop — headline/CTA must sit in middle band.
- 9:16 (Stories/Reels cover): extend bg, re-center content vertically;
  keep text out of top 250px and bottom 300px (UI overlays).

## Fonts
Free only by default: Noto Sans (Black/Bold/Regular) — present on Linux,
free on Google Fonts everywhere. Client-supplied licensed fonts:
ship the file name in brand.json + install note in README.
