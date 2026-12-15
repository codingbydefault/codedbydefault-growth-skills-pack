# Brand Reference — single source of truth for all visuals

Every image/video/template we produce reads its tokens from here.
**One folder per brand. No brand folder = no generation** (create it from
`_template-brand/` first).

## Structure

```
brand-reference/
  <brand>/
    brand.json     # colors (hex), fonts, logo_text, handle, ratios,
                   # image style, video spec, voice  ← THE contract
    logo/          # logo files (svg/png/wordmark)
    references/    # approved example images (style match targets)
  _template-brand/ # blank starter — copy, rename, fill tokens
  demo-cleaning/   # demo: local cleaning service (amber/dark)
  demo-physio/     # demo: physio practice (calm blue)
  codedbydefault/  # CodedByDefault (teal/dark) + official poster references
```

## brand.json contract

```json
{
  "business": "Name", "handle": "@handle", "logo_text": "LOGO | Name",
  "colors": { "bg": "#0A0F0E", "bg2": "#0D1512", "accent": "#2DD4BF",
              "text": "#F4FBF9", "muted": "#8FB5AD" },
  "fonts": { "head": "Noto Sans Black", "body": "Noto Sans" },
  "size": { "w": 1080, "h": 1350 },
  "image": { "ratios": {"feed": "4:5 1080x1350", "square": "1:1 1080x1080", "story": "9:16 1080x1920"}, "style": "..." },
  "video": { "aspect": "9:16", "w": 1080, "h": 1920, "fps": 30,
             "caption_style": "...", "intro": "...", "outro": "..." },
  "voice": "language + tone in one line"
}
```

Consumers: `social-template-builder` (posters), `image-studio` (images),
`video-studio` (Reels/Shorts). Update tokens here — never hard-code a brand
color/font/logo anywhere else.

## Hard rule — client/project brands are untouchable

Logos, colors and fonts of brands we work on (client projects, portfolio products like DefaultStackR/BUMPR/Fodmap Tracker/GeregeldWerk) may **never** be altered, recolored or restyled. Brand-token changes apply only to the selected brand's own sections/files. Global find-replace on CSS is forbidden — scope every color change to the owning brand's selectors/files. (Learned 2026-12-15: a global violet→orange replace hit DefaultStackR/BUMPR accents; reverted.)
