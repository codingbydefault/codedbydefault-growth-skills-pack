#!/usr/bin/env python3
"""Extract a structured text inventory from a (static) website. Stdlib only.

Records pages, headings, body blocks, links, CTA candidates (anchors/buttons
with href/kind), forms (action/method/fields), images, title/meta and candidate
claims (deduplicated, UNVERIFIED). Also falls back to internal homepage links
when no sitemap exists.
"""
import argparse, json, os, re, sys, urllib.request, urllib.error
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, urldefrag

CTA_WORDS = re.compile(
    r"\b(get|start|request|book|contact|download|try|buy|order|join|subscribe|"
    r"explore|learn|see|view|read|call|schedule|apply|claim|save|shop|"
    r"vraag|plan|boek|neem|stuur|bekijk|lees|probeer|bestel|koop|start|"
    r"neem contact|offerte|quickscan|gids|download)\b", re.I)

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta = ""
        self.headings = []
        self.blocks = []
        self.ctas = []
        self.images = []
        self.links = []
        self.forms = []
        self._cur = None
        self._buf = ""
        self._skip = 0
        self._skip_blocks = 0
        self._href = ""
        self._anchor = None
        self._anchor_buf = ""
        self._form = None
        self._button = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in ("script", "style", "noscript", "svg"):
            self._skip += 1
        if tag in ("nav", "header", "footer"):
            self._skip_blocks += 1
        if tag == "meta" and a.get("name", "").lower() == "description":
            self.meta = a.get("content", "")
        if tag == "img" and self._skip == 0:
            self.images.append({"src": a.get("src", ""), "alt": a.get("alt", "")})
        if tag == "form" and self._skip == 0:
            self._form = {"action": a.get("action", ""), "method": (a.get("method") or "get").lower(),
                          "fields": [], "submit_text": ""}
        if tag in ("input", "textarea", "select") and self._form is not None and self._skip == 0:
            typ = a.get("type", tag if tag != "input" else "text")
            if typ not in ("hidden", "submit", "button") or a.get("name"):
                self._form["fields"].append({"name": a.get("name", ""), "type": typ})
        if tag == "a" and self._skip == 0:
            self._anchor = {"href": a.get("href", ""), "class": a.get("class", ""),
                            "role": a.get("role", ""), "attrs": a}
            self._anchor_buf = ""
        if tag == "button" and self._skip == 0:
            self._button = {"href": a.get("data-href", "") or a.get("formaction", ""), "type": a.get("type", "")}
            self._buf = ""
        if tag in ("h1", "h2", "h3", "h4", "p", "li") and self._skip == 0 and self._skip_blocks == 0:
            self._cur = tag
            self._buf = ""

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self._skip:
            self._skip -= 1
        if tag in ("nav", "header", "footer") and self._skip_blocks:
            self._skip_blocks -= 1
        if self._cur and tag == self._cur:
            txt = " ".join(self._buf.split()).strip()
            if txt:
                if tag.startswith("h"):
                    self.headings.append({"level": tag, "text": txt})
                else:
                    self.blocks.append(txt)
            self._cur = None
            self._buf = ""
        if tag == "a" and self._anchor is not None:
            txt = " ".join(self._anchor_buf.split()).strip()
            if txt or self._anchor["href"]:
                href = self._anchor["href"]
                self.links.append({"text": txt, "href": href})
                looks_cta = bool(CTA_WORDS.search(txt)) or bool(
                    re.search(r"btn|button|cta", self._anchor["class"] + " " + self._anchor["attrs"].get("data-cta", ""), re.I)
                ) or self._anchor["role"] == "button"
                if looks_cta:
                    self.ctas.append({
                        "kind": "link", "text": txt, "href": href,
                        "anchor_only": href.startswith("#") or href == "",
                    })
            self._anchor = None
            self._anchor_buf = ""
        if tag == "button" and self._button is not None:
            txt = " ".join(self._buf.split()).strip()
            if txt:
                href = self._button.get("href", "")
                self.ctas.append({"kind": "button", "text": txt, "href": href,
                                  "anchor_only": href.startswith("#") or href == "",
                                  "button_type": self._button.get("type", "")})
            self._button = None
            self._buf = ""
        if tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None

    def handle_data(self, d):
        if self._skip:
            return
        if self._anchor is not None:
            self._anchor_buf += d + " "
        if self._form is not None and self._cur is None:
            t = " ".join(d.split())
            if t and len(t) < 60 and self._form["submit_text"] == "":
                pass
        if self._cur and not self._skip_blocks:
            self._buf += d + " "
        elif self._button is not None:
            self._buf += d + " "


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (content-inventory)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "ignore")


def same_origin(base, url):
    return urlparse(base).netloc == urlparse(url).netloc


def discover_urls(base, max_pages):
    base = base.rstrip("/") + "/"
    urls = []
    try:
        sm = fetch(urljoin(base, "/sitemap.xml"))
        urls = re.findall(r"<loc>([^<]+)</loc>", sm)
    except Exception as e:
        print(f"# sitemap unavailable: {e}", file=sys.stderr)
    if not urls:
        try:
            html = fetch(base)
            for href in re.findall(r'<a[^>]+href="([^"]+)"', html):
                u, _ = urldefrag(urljoin(base, href))
                if same_origin(base, u):
                    urls.append(u)
        except Exception as e:
            print(f"# link discovery failed: {e}", file=sys.stderr)
        urls = [base] + urls
    clean = []
    for u in urls:
        u, _ = urldefrag(u.strip())
        if u and same_origin(base, u) and u not in clean:
            clean.append(u)
    return clean[:max_pages]


CLAIM_RE = re.compile(
    r".{0,40}(\d+[%+]?|\d+\s*(klanten|clients|projecten|projects|jaren|years)|"
    r"gemaakt voor|trusted by|resultaten|within \d+|garantie|guarantee).{0,60}", re.I)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=50)
    a = ap.parse_args(argv)
    base = a.base.rstrip("/") + "/"
    urls = discover_urls(base, a.max)
    pages, claims, seen_claims = [], [], set()
    for u in urls:
        try:
            html_text = fetch(u)
        except Exception as e:
            print(f"# skip {u}: {e}", file=sys.stderr)
            continue
        p = P()
        p.feed(html_text)
        page = {
            "url": u, "title": p.title, "meta": p.meta,
            "headings": p.headings, "blocks": p.blocks,
            "ctas": p.ctas, "images": p.images,
            "links": p.links, "forms": p.forms,
        }
        pages.append(page)
        candidates = [p.title, p.meta] + p.blocks + [h["text"] for h in p.headings]
        for text in candidates:
            text = " ".join((text or "").split())
            if text and CLAIM_RE.search(text):
                key = (u, text[:220])
                if key not in seen_claims:
                    seen_claims.add(key)
                    claims.append({"text": text[:220], "page": u, "status": "UNVERIFIED"})
    os.makedirs(a.out, exist_ok=True)
    inv = {"base": base, "pages": pages, "claims": claims}
    with open(f"{a.out}/content-inventory.json", "w", encoding="utf-8") as f:
        json.dump(inv, f, indent=2, ensure_ascii=False)
    md = [f"# Content inventory — {base}\n", f"Pages extracted: {len(pages)}\n",
          "Note: static HTML extraction. JS-rendered content/forms may be missing — verify in a browser before calling a CTA dead.\n"]
    for pg in pages:
        md.append(f"\n## {pg['url']}\n**Title:** {pg['title']}\n**Meta:** {pg['meta']}\n")
        for h in pg["headings"]:
            md.append(f"- {h['level']}: {h['text']}")
        md.append("\n### Body\n" + "\n\n".join(pg["blocks"]))
        md.append("\n### CTAs (candidates — verify against rendered DOM/forms)\n")
        for c in pg["ctas"]:
            flag = " (anchor-only)" if c.get("anchor_only") else ""
            md.append(f"- [{c.get('kind')}] {c['text']} → {c.get('href') or '(form/JS action)'}{flag}")
        if not pg["ctas"]:
            md.append("- none captured")
        if pg["forms"]:
            md.append("\n### Forms\n")
            for fm in pg["forms"]:
                fields = ", ".join(f"{f['name']}:{f['type']}" for f in fm["fields"]) or "none captured"
                md.append(f"- action=`{fm['action'] or '(JS)'}` method={fm['method']} fields: {fields}")
        else:
            md.append("\n### Forms\n- none captured (JS forms may be missed)")
        if pg["links"]:
            md.append("\n### Links (all)\n" + "\n".join(f"- {l['text']} → {l['href']}" for l in pg["links"][:80]))
    md.append("\n## Claims (UNVERIFIED — confirm before rewriting)\n")
    md += [f"- [{c['page']}] {c['text']}" for c in claims] or ["- none detected"]
    with open(f"{a.out}/content-inventory.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"# {len(pages)} pages, {len(claims)} candidate claims -> {a.out}/content-inventory.md")


if __name__ == "__main__":
    main()
