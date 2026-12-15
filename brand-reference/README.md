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
