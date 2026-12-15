#!/usr/bin/env python3
"""Render a social template PNG from brand tokens + layout.

SVG source is written next to the PNG (editable). Requires rsvg-convert + the
brand's pinned logo in brand.json (`logo.primary` + `logo.sha256`).

Archetypes (6): hook, teach, proof, offer, quote, beforeafter
Formats: feed (4:5 1080x1350, default), square (1:1 1080x1080),
         story (9:16 1080x1920, content kept out of the UI safe zones)

Usage:
  render.py --brand ../../brand-reference/<brand>/brand.json --layout hook \
    --kicker "STOP DOING THIS" --lines "YOUR ADMIN|ATE YOUR|EVENING." \
    --sub "Again. Let's fix that." [--cta 'DM "AUDIT"'] --out out/hook.png
  render.py --brand brand.json --layout teach --lines "3 MISTAKES" \
    --items "Copy-paste quotes|Manual reminders|No follow-up" --out out/teach.png
  render.py --brand brand.json --layout proof --lines "LIVE IN 60s" \
    --image screenshot.png --out out/proof.png
  render.py --brand brand.json --layout beforeafter --lines "FROM CHAOS TO ONE FLOW" \
    --before "Offerte in Word" --after "Offerte in 1 klik" --out out/ba.png
"""
import argparse, base64, html, json, os, struct, subprocess, sys
from pathlib import Path

FORMATS = {
    "feed":   {"w": 1080, "h": 1350, "m": 80, "top_rule": 150, "kicker_y": 215, "head_y": 300,
               "base_head": 104, "sub_size": 44, "footer_rule": 1180, "footer_y": 1250,
               "logo_h": 58, "cta_h": 92, "cta_font": 40, "footer_font": 36},
    "square": {"w": 1080, "h": 1080, "m": 70, "top_rule": 105, "kicker_y": 165, "head_y": 235,
               "base_head": 72, "sub_size": 32, "footer_rule": 930, "footer_y": 1005,
               "logo_h": 46, "cta_h": 70, "cta_font": 32, "footer_font": 28},
    "story":  {"w": 1080, "h": 1920, "m": 80, "top_rule": 250, "kicker_y": 315, "head_y": 400,
               "base_head": 104, "sub_size": 44, "footer_rule": 1500, "footer_y": 1580,
               "logo_h": 64, "cta_h": 92, "cta_font": 40, "footer_font": 36},
}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def luminance(hex_color):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except Exception:
        return 0.0
    def ch(v):
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def pick_accent_text(brand, accent):
    c = brand.get("colors", {})
    if c.get("accent_text"):
        return c["accent_text"]
    return c.get("bg", "#0A0F0E") if luminance(accent) > 0.35 else c.get("text", "#F4FBF9")


def img_ratio(path):
    try:
        data = path.read_bytes()
        if data.startswith(b"\x89PNG"):
            w, h = struct.unpack(">II", data[16:24])
            return w / h
        if data[:2] == b"\xff\xd8":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xC0, 0xC2):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w / h
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
        if path.suffix.lower() == ".svg":
            import re
            txt = path.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r'viewBox="([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)"', txt)
            if m:
                return float(m.group(3)) / float(m.group(4))
            wm = re.search(r'width="([\d.]+)', txt); hm = re.search(r'height="([\d.]+)', txt)
            if wm and hm:
                return float(wm.group(1)) / float(hm.group(1))
    except Exception:
        pass
    return 1.0


def load_logo(brand_path, brand, allow_text_fallback=False):
    """Return (data_uri, width, height) for the pinned logo, or None."""
    logo = brand.get("logo")
    if not isinstance(logo, dict) or not logo.get("primary"):
        if allow_text_fallback:
            return None
        raise SystemExit("FAIL: brand.json has no logo.primary — pin the official logo with "
                         "tools/brand_guard.py pin ... (or pass --allow-text-logo for a draft only)")
    bdir = brand_path.parent.resolve()
    p = (brand_path.parent / logo["primary"]).resolve()
    try:
        p.relative_to(bdir)
    except ValueError:
        raise SystemExit(f"FAIL: logo.primary escapes brand folder: {logo['primary']}")
    if not p.is_file():
        raise SystemExit(f"FAIL: logo file missing: {p}")
    if logo.get("sha256"):
        import hashlib
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual.lower() != str(logo["sha256"]).lower():
            raise SystemExit("FAIL: logo hash mismatch — logo changed on disk. Re-pin with "
                             "tools/brand_guard.py pin after founder confirmation.")
    suffix = p.suffix.lower()
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}.get(suffix)
    if not mime:
        raise SystemExit(f"FAIL: unsupported logo file type: {p.suffix}")
    uri = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    return uri, img_ratio(p)


def fit_size(lines, base, maxw):
    size = base
    while size > 36:
        if all(len(l) * 0.72 * size * (1.12 if l.isupper() else 1) <= maxw for l in lines):
            return size
        size -= 6
    return size


def wrap_text(text, size, maxw):
    if not text:
        return []
    words = str(text).split()
    max_chars = max(8, int(maxw / (size * 0.55)))
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def svg_for(brand, brand_path, fmt, layout, kicker, lines, sub, cta, quote_by,
            items, zone_text, image_path, before, after, allow_text_logo):
    F = FORMATS[fmt]
    W, H, m = F["w"], F["h"], F["m"]
    maxw = W - 2 * m
    c = brand["colors"]
    bg, bg2 = c.get("bg", "#0A0F0E"), c.get("bg2", c.get("bg", "#0D1512"))
    accent, text, muted = c.get("accent", "#2DD4BF"), c.get("text", "#F4FBF9"), c.get("muted", "#8FB5AD")
    panel = c.get("panel", bg2)
    accent_text = pick_accent_text(brand, accent)
    head_font = esc(brand.get("fonts", {}).get("head", "Noto Sans Black"))
    body_font = esc(brand.get("fonts", {}).get("body", "Noto Sans"))
    logo = load_logo(Path(brand_path), brand, allow_text_logo)

    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    out.append(f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
               f'<stop offset="0" stop-color="{esc(bg2)}"/><stop offset="1" stop-color="{esc(bg)}"/></linearGradient>'
               f'<radialGradient id="glow"><stop offset="0" stop-color="{esc(accent)}" stop-opacity="0.35"/>'
               f'<stop offset="1" stop-color="{esc(accent)}" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    out.append(f'<circle cx="{W - m - 100}" cy="{F["top_rule"] + 30}" r="420" fill="url(#glow)"/>')
    out.append(f'<rect x="{m}" y="{F["top_rule"]}" width="{maxw}" height="6" fill="{esc(accent)}"/>')
    if kicker:
        out.append(f'<text x="{m}" y="{F["kicker_y"]}" font-family="{body_font}" font-weight="700" font-size="{int(F["base_head"]*0.33)}" letter-spacing="6" fill="{esc(accent)}">{esc(kicker.upper())}</text>')

    # headline block
    head_lines = [l for l in (lines or "").split("|") if l.strip()]
    if not head_lines:
        head_lines = [brand.get("business", "")]
    fs = fit_size(head_lines, F["base_head"], maxw)
    lh = int(fs * 1.18)
    y = F["head_y"]
    for ln in head_lines:
        out.append(f'<text x="{m}" y="{y}" font-family="{head_font}" font-weight="900" font-size="{fs}" fill="{esc(text)}">{esc(ln)}</text>')
        y += lh
    cursor_bottom = y - lh + int(fs * 0.25)

    # subline
    sub_lines = wrap_text(sub, F["sub_size"], maxw)
    sub_y = cursor_bottom + int(F["sub_size"] * 0.7)
    for sl in sub_lines:
        out.append(f'<text x="{m}" y="{sub_y}" font-family="{body_font}" font-size="{F["sub_size"]}" fill="{esc(muted)}">{esc(sl)}</text>')
        sub_y += int(F["sub_size"] * 1.3)
    content_bottom = (sub_y - int(F["sub_size"] * 1.3)) + int(F["sub_size"] * 0.25) if sub_lines else cursor_bottom

    # quote attribution
    if layout == "quote" and quote_by:
        qy = content_bottom + int(F["sub_size"] * 1.2)
        out.append(f'<text x="{m}" y="{qy}" font-family="{body_font}" font-size="{F["sub_size"]}" fill="{esc(muted)}">— {esc(quote_by)}</text>')
        content_bottom = qy + int(F["sub_size"] * 0.2)

    content_limit = F["footer_rule"] - 32
    cta_y = content_limit - F["cta_h"] if cta else None
    zone_top = content_bottom + 48
    avail_bottom = (cta_y - 32) if cta_y is not None else content_limit
    avail_h = avail_bottom - zone_top

    # zone content (proof / teach / beforeafter)
    item_list = [i.strip() for i in (items or "").split("|") if i.strip()]
    zone_drawn = False
    if layout == "teach" and item_list and avail_h >= 110:
        zh = min(max(110, 68 * len(item_list) + 52), avail_h)
        out.append(f'<rect x="{m}" y="{zone_top}" width="{maxw}" height="{zh}" rx="24" fill="{esc(panel)}" stroke="{esc(accent)}" stroke-opacity="0.5"/>')
        n = len(item_list)
        row_h = min(86, (zh - 30) / n)
        ifs = int(min(38, max(24, row_h * 0.46)))
        for i, it in enumerate(item_list):
            ty = zone_top + 24 + row_h * i + row_h * 0.62
            out.append(f'<circle cx="{m + 48}" cy="{ty - ifs*0.32}" r="{int(ifs*0.48)}" fill="{esc(accent)}"/>')
            out.append(f'<text x="{m + 48}" y="{ty}" text-anchor="middle" font-family="{body_font}" font-weight="700" font-size="{int(ifs*0.58)}" fill="{esc(accent_text)}">{i+1}</text>')
            out.append(f'<text x="{m + 112}" y="{ty}" font-family="{body_font}" font-weight="700" font-size="{ifs}" fill="{esc(text)}">{esc(it)}</text>')
        zone_bottom = zone_top + zh
        zone_drawn = True
    elif layout == "proof" and (image_path or zone_text) and avail_h >= 110:
        zh = min(320, avail_h)
        out.append(f'<defs><clipPath id="zoneclip"><rect x="{m}" y="{zone_top}" width="{maxw}" height="{zh}" rx="24"/></clipPath></defs>')
        out.append(f'<rect x="{m}" y="{zone_top}" width="{maxw}" height="{zh}" rx="24" fill="{esc(panel)}" stroke="{esc(accent)}" stroke-opacity="0.5"/>')
        if image_path:
            ip = Path(image_path)
            if not ip.is_file():
                raise SystemExit(f"FAIL: proof image missing: {image_path}")
            mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(ip.suffix.lower())
            if not mime:
                raise SystemExit(f"FAIL: unsupported proof image type: {ip.suffix}")
            uri = f"data:{mime};base64," + base64.b64encode(ip.read_bytes()).decode("ascii")
            out.append(f'<g clip-path="url(#zoneclip)"><image x="{m}" y="{zone_top}" width="{maxw}" height="{zh}" preserveAspectRatio="xMidYMid slice" href="{uri}"/></g>')
        else:
            zlines = wrap_text(zone_text, 40, maxw - 100)
            start = zone_top + zh / 2 - (len(zlines) - 1) * 26
            for i, zl in enumerate(zlines):
                out.append(f'<text x="{W/2:.0f}" y="{start + i*52:.0f}" text-anchor="middle" font-family="{body_font}" font-size="40" fill="{esc(muted)}">{esc(zl)}</text>')
        zone_bottom = zone_top + zh
        zone_drawn = True
    elif layout == "beforeafter" and (before or after) and avail_h >= 130:
        zh = min(340, avail_h)
        gap = 24
        pw = (maxw - gap) / 2
        for idx, (label, txt, fill, tcol) in enumerate([
            ("BEFORE", before or "", panel, muted),
            ("AFTER", after or "", accent, accent_text),
        ]):
            px = m + idx * (pw + gap)
            out.append(f'<rect x="{px:.0f}" y="{zone_top}" width="{pw:.0f}" height="{zh}" rx="24" fill="{esc(panel)}" stroke="{esc(accent if idx else muted)}" stroke-opacity="0.5"/>')
            out.append(f'<rect x="{px+30:.0f}" y="{zone_top+24}" width="120" height="38" rx="19" fill="{esc(accent if idx else muted)}"/>')
            out.append(f'<text x="{px+90:.0f}" y="{zone_top+50}" text-anchor="middle" font-family="{body_font}" font-weight="700" font-size="22" letter-spacing="2" fill="{esc(accent_text if idx else bg)}">{label}</text>')
            tfs = 36 if len(txt) < 40 else 30
            tlines = wrap_text(txt, tfs, pw - 60)
            ty = zone_top + 110
            for tl in tlines[:6]:
                out.append(f'<text x="{px+30:.0f}" y="{ty}" font-family="{body_font}" font-weight="700" font-size="{tfs}" fill="{esc(tcol)}">{esc(tl)}</text>')
                ty += int(tfs * 1.25)
        zone_bottom = zone_top + zh
        zone_drawn = True
    else:
        zone_bottom = content_bottom

    # CTA chip
    if cta:
        cwidth = max(360, min(maxw, int(52 + len(cta) * F["cta_font"] * 0.58)))
        out.append(f'<rect x="{m}" y="{cta_y}" width="{cwidth}" height="{F["cta_h"]}" rx="{F["cta_h"]//2}" fill="{esc(accent)}"/>')
        out.append(f'<text x="{m + cwidth/2:.0f}" y="{cta_y + int(F["cta_h"]*0.66)}" text-anchor="middle" font-family="{body_font}" font-weight="700" font-size="{F["cta_font"]}" fill="{esc(accent_text)}">{esc(cta)}</text>')

    # footer: phone/logo safe area
    out.append(f'<rect x="{m}" y="{F["footer_rule"]}" width="{maxw}" height="2" fill="{esc(accent)}" opacity="0.35"/>')
    if logo:
        uri, ratio = logo
        lh = F["logo_h"]
        maxlw = 260
        lw = min(maxlw, lh * ratio)
        out.append(f'<image x="{m}" y="{F["footer_y"] - lh}" width="{lw:.0f}" height="{lh}" preserveAspectRatio="xMinYMid meet" href="{uri}"/>')
        out.append(f'<text x="{W - m}" y="{F["footer_y"]}" text-anchor="end" font-family="{body_font}" font-weight="700" font-size="{F["footer_font"]}" fill="{esc(muted)}">{esc(brand.get("handle", ""))}</text>')
    else:
        out.append(f'<text x="{m}" y="{F["footer_y"]}" font-family="{body_font}" font-weight="700" font-size="{F["footer_font"]}" fill="{esc(muted)}">{esc(brand.get("handle", ""))}</text>')
        out.append(f'<text x="{W - m}" y="{F["footer_y"]}" text-anchor="end" font-family="{body_font}" font-weight="700" font-size="{F["footer_font"]}" fill="{esc(muted)}">{esc(brand.get("logo_text", ""))}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", required=True, help="path to brand-reference/<slug>/brand.json")
    ap.add_argument("--layout", default="hook", choices=["hook", "teach", "proof", "offer", "quote", "beforeafter"])
    ap.add_argument("--format", default="feed", choices=sorted(FORMATS))
    ap.add_argument("--kicker", default="")
    ap.add_argument("--lines", required=True, help="headline lines separated by |")
    ap.add_argument("--sub", default="")
    ap.add_argument("--cta", default="")
    ap.add_argument("--quote-by", default="")
    ap.add_argument("--items", default="", help="teach items separated by |")
    ap.add_argument("--zone-text", default="", help="proof zone text when no --image")
    ap.add_argument("--image", default="", help="proof zone screenshot/image (embedded, clipped)")
    ap.add_argument("--before", default="")
    ap.add_argument("--after", default="")
    ap.add_argument("--allow-text-logo", action="store_true", help="draft only: render without a pinned logo")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)

    brand_path = Path(a.brand)
    try:
        brand = json.loads(brand_path.read_text(encoding="utf-8"))
    except Exception as e:
        raise SystemExit(f"FAIL: cannot read brand.json {brand_path}: {e}")
    svg = svg_for(brand, brand_path, a.format, a.layout, a.kicker, a.lines, a.sub, a.cta,
                  a.quote_by, a.items, a.zone_text, a.image, a.before, a.after, a.allow_text_logo)
    svg_path = os.path.splitext(a.out)[0] + ".svg"
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    Path(svg_path).write_text(svg, encoding="utf-8")
    F = FORMATS[a.format]
    subprocess.run(["rsvg-convert", "-w", str(F["w"]), "-h", str(F["h"]), svg_path, "-o", a.out], check=True)
    print(f"OK {a.out} (+ {svg_path}) {F['w']}x{F['h']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
