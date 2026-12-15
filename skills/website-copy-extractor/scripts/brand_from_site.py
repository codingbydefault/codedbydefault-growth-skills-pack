#!/usr/bin/env python3
"""Build a brand-reference folder from a live website.

Downloads logo candidates, extracts palette (hex colors from inline styles,
linked CSS, theme-color), fonts (font-family stacks + @font-face), and writes:
  <out>/brand.json        (tokens in pack contract + detected extras)
  <out>/logo/             (downloaded logo/favicon/og-image candidates)
  <out>/PALETTE.md        (detected colors ranked by frequency)
  <out>/FONTS.md          (detected font stacks)
Stdlib only. Read-only against the site.
Usage: brand_from_site.py https://example.com --out ../../brand-reference/<brand>/website
"""
import argparse, collections, json, os, re, sys, urllib.request
from urllib.parse import urljoin, urlparse

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (brand-extractor)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(), r.headers.get_content_type()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    base = a.base.rstrip("/") + "/"
    html_b, _ = fetch(base)
    html = html_b.decode("utf-8", "ignore")
    os.makedirs(f"{a.out}/logo", exist_ok=True)

    # --- CSS sources: inline <style> + linked stylesheets ---
    css_texts = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
    for href in re.findall(r'href="([^"]+\.css[^"]*)"', html)[:6]:
        try:
            b, _ = fetch(urljoin(base, href)); css_texts.append(b.decode("utf-8", "ignore"))
        except Exception as e:
            print(f"# css skip {href}: {e}", file=sys.stderr)
    css_all = "\n".join(css_texts) + "\n" + html

    # --- palette: hex frequency in CSS contexts (vars, color props, backgrounds) ---
    hexes = re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", css_all)
    def norm(h):
        h = h.lower()
        return "#" + (h if len(h) == 6 else "".join(c * 2 for c in h))
    ranked = collections.Counter(norm(h) for h in hexes)
    top = ranked.most_common(12)
    theme = (re.search(r'name="theme-color" content="(#[0-9a-fA-F]{6})"', html) or [None, None])[1]

    # --- fonts ---
    fonts = collections.Counter(re.findall(r"font-family:\s*([^;}]+)", css_all))
    font_stacks = [f.strip() for f, _ in fonts.most_common(6)]

    # --- logo candidates ---
    cands = []
    for pat in [r'<link[^>]+rel="icon"[^>]+href="([^"]+)"',
                r'<link[^>]+href="([^"]+)"[^>]+rel="icon"',
                r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"',
                r'<meta[^>]+content="([^"]+)"[^>]+property="og:image"']:
        cands += re.findall(pat, html)
    for src in re.findall(r'<img[^>]+src="([^"]+)"', html):
        if re.search(r"logo|icon|brand", src, re.I): cands.append(src)
    saved = []
    for i, c in enumerate(dict.fromkeys(cands)):
        u = urljoin(base, c)
        try:
            data, _ = fetch(u)
            name = os.path.basename(urlparse(u).path) or f"logo-{i}.png"
            if "." not in name: name += ".png"
            open(f"{a.out}/logo/{name}", "wb").write(data)
            saved.append(name)
        except Exception as e:
            print(f"# logo skip {u}: {e}", file=sys.stderr)

    # --- title / handle guess ---
    title = (re.search(r"<title>([^<]+)</title>", html) or [None, ""])[1].strip()
    ogtitle = (re.search(r'property="og:title" content="([^"]+)"', html) or [None, ""])[1]
    brand_name = (ogtitle or title).split("—")[0].split("|")[0].strip() or urlparse(base).netloc
    domain = urlparse(base).netloc.replace("www.", "")

    def pick(role_words, default):
        for hx, _ in top:
            if any(w in hx for w in role_words): return hx
        return default

    brand = {
        "business": brand_name,
        "handle": "@" + re.sub(r"[^a-z0-9_.]", "", brand_name.lower().replace(" ", "")),
        "logo_text": brand_name,
        "colors": {
            "bg": pick([], top[0][0] if top else "#0A0F0E"),
            "accent": top[1][0] if len(top) > 1 else "#2DD4BF",
            "text": "#F4FBF9",
            "muted": "#8FB5AD",
        },
        "detected": {
            "palette_ranked": [{"hex": h, "count": n} for h, n in top],
            "theme_color": theme,
            "fonts": font_stacks,
            "logo_files": saved,
        },
        "fonts": {"head": "Noto Sans Black", "body": "Noto Sans"},
        "size": {"w": 1080, "h": 1350},
        "image": {"ratios": {"feed": "4:5 1080x1350", "square": "1:1 1080x1080", "story": "9:16 1080x1920"},
                  "style": "derived from site — review PALETTE.md/FONTS.md"},
        "video": {"aspect": "9:16", "w": 1080, "h": 1920, "fps": 30,
                  "caption_style": "bold bottom-center, brand accent highlight",
                  "intro": "1s logo sting (optional)", "outro": "handle card"},
        "voice": "set from voice-profile / founder lane after extractor text run",
        "source": {"url": base, "title": title},
    }
    json.dump(brand, open(f"{a.out}/brand.json", "w"), indent=2, ensure_ascii=False)
    with open(f"{a.out}/PALETTE.md", "w") as f:
        f.write(f"# Palette detected from {base}\n\n")
        for h, n in top: f.write(f"- `{h}` — {n}×\n")
        if theme: f.write(f"- theme-color: `{theme}`\n")
    with open(f"{a.out}/FONTS.md", "w") as f:
        f.write(f"# Fonts detected from {base}\n\n")
        for s in font_stacks: f.write(f"- `{s}`\n")
    print(f"# brand folder -> {a.out} | logos={saved} | top colors={[h for h,_ in top[:4]]} | fonts={font_stacks[:2]}")

if __name__ == "__main__":
    main()
