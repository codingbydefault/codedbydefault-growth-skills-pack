#!/usr/bin/env python3
"""Render a social template PNG from brand tokens + layout.

SVG source is written next to the PNG (editable). Requires rsvg-convert.
Usage:
  render.py --brand brand.json --layout hook --kicker "..." \
            --lines "LINE1|LINE2|LINE3" --sub "..." [--cta 'DM "AUDIT"'] \
            --out out/post.png
Layouts: hook, teach, proof, offer, quote
"""
import argparse, json, os, subprocess, sys

def fit_size(lines, base=104, maxw=920):
    # rough Noto Sans Black advance ~0.72em per char (uppercase wider)
    size = base
    while size > 40:
        if all(len(l) * 0.72 * size * (1.12 if l.isupper() else 1) <= maxw for l in lines):
            return size
        size -= 6
    return size

def svg_for(b, layout, kicker, lines, sub, cta, quote_by=""):
    W, H = b["size"]["w"], b["size"]["h"]
    c = b["colors"]
    fs = fit_size(lines.split("|"))
    lh = int(fs * 1.18)
    y = 300
    head = ""
    for ln in lines.split("|"):
        head += f'<text x="80" y="{y}" font-family="{b["fonts"]["head"]}" font-weight="900" font-size="{fs}" fill="{c["text"]}">{ln}</text>\n'
        y += lh
    cta_el = ""
    if cta:
        cta_el = (f'<rect x="80" y="880" width="520" height="92" rx="46" fill="{c["accent"]}"/>'
                  f'<text x="340" y="940" text-anchor="middle" font-family="{b["fonts"]["body"]}" font-weight="700" font-size="40" fill="#06231e">{cta}</text>')
    by_el = f'<text x="80" y="{y+120}" font-family="{b["fonts"]["body"]}" font-size="40" fill="{c["muted"]}">— {quote_by}</text>' if quote_by else ""
    zone = ""
    if layout == "proof":
        zone = (f'<rect x="80" y="700" width="920" height="340" rx="24" fill="#0d1a17" stroke="{c["accent"]}" stroke-opacity="0.5"/>'
                f'<text x="540" y="885" text-anchor="middle" font-family="{b["fonts"]["body"]}" font-size="36" fill="{c["muted"]}">[ SCREEN / DEMO ZONE ]</text>')
    if layout == "teach":
        zone = (f'<rect x="80" y="700" width="920" height="300" rx="24" fill="#0d1a17" stroke="{c["accent"]}" stroke-opacity="0.5"/>'
                f'<text x="540" y="865" text-anchor="middle" font-family="{b["fonts"]["body"]}" font-size="36" fill="{c["muted"]}">[ 3 LIST ITEMS ]</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{c["bg2"]}"/><stop offset="1" stop-color="{c["bg"]}"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{c["accent"]}" stop-opacity="0.35"/><stop offset="1" stop-color="{c["accent"]}" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<circle cx="900" cy="180" r="420" fill="url(#glow)"/>
<rect x="80" y="150" width="920" height="6" fill="{c["accent"]}"/>
<text x="80" y="215" font-family="{b['fonts']['body']}" font-weight="700" font-size="34" letter-spacing="6" fill="{c["accent"]}">{kicker.upper()}</text>
{head}
<text x="80" y="{y+70}" font-family="{b["fonts"]["body"]}" font-size="44" fill="{c["muted"]}">{sub}</text>
{zone}{cta_el}{by_el}
<rect x="80" y="1180" width="920" height="2" fill="{c["accent"]}" opacity="0.35"/>
<text x="80" y="1250" font-family="{b["fonts"]["body"]}" font-weight="700" font-size="36" fill="{c["muted"]}">{b["handle"]}</text>
<text x="1000" y="1250" text-anchor="end" font-family="{b["fonts"]["body"]}" font-weight="700" font-size="36" fill="{c["muted"]}">{b["logo_text"]}</text>
</svg>'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brand", required=True)
    ap.add_argument("--layout", default="hook", choices=["hook","teach","proof","offer","quote"])
    ap.add_argument("--kicker", default="")
    ap.add_argument("--lines", required=True, help="headline lines separated by |")
    ap.add_argument("--sub", default="")
    ap.add_argument("--cta", default="")
    ap.add_argument("--quote-by", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    b = json.load(open(a.brand))
    svg = svg_for(b, a.layout, a.kicker, a.lines, a.sub, a.cta, a.quote_by)
    svg_path = os.path.splitext(a.out)[0] + ".svg"
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(svg_path, "w").write(svg)
    subprocess.run(["rsvg-convert","-w",str(b["size"]["w"]),"-h",str(b["size"]["h"]),svg_path,"-o",a.out], check=True)
    print(f"OK {a.out} (+ {svg_path})")

if __name__ == "__main__":
    main()
