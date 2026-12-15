#!/usr/bin/env python3
"""Extract structured text inventory from a (static) website. Stdlib only."""
import argparse, json, re, sys, urllib.request, urllib.error
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title=""; self.meta=""; self.headings=[]; self.blocks=[]
        self.ctas=[]; self.images=[]; self.links=[]
        self._cur=None; self._buf=""; self._skip=0; self._href=""
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("script","style","noscript"): self._skip+=1
        if tag=="meta" and a.get("name","").lower()=="description": self.meta=a.get("content","")
        if tag=="img": self.images.append({"src":a.get("src",""),"alt":a.get("alt","")})
        if tag=="a": self.links.append(a.get("href","")); self._href=a.get("href","")
        if tag in ("h1","h2","h3","p","li","button","title"):
            self._cur=tag; self._buf=""
    def handle_endtag(self,tag):
        if tag in ("script","style","noscript") and self._skip: self._skip-=1
        if self._cur and tag==self._cur:
            txt=" ".join(self._buf.split()).strip()
            if txt:
                if tag=="title": self.title=txt
                elif tag.startswith("h"): self.headings.append({"level":tag,"text":txt})
                elif tag=="button": self.ctas.append({"text":txt,"href":self._href})
                else: self.blocks.append(txt)
            self._cur=None; self._buf=""
        if tag=="a" and self._buf.strip() and self._cur is None:
            pass
    def handle_data(self,d):
        if not self._skip and self._cur: self._buf+=d+" "

def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (content-inventory)"})
    with urllib.request.urlopen(req,timeout=25) as r:
        return r.read().decode("utf-8","ignore")

def sitemap_urls(base):
    urls=[]
    try:
        sm=fetch(urljoin(base,"/sitemap.xml"))
        urls=re.findall(r"<loc>([^<]+)</loc>",sm)
    except Exception as e:
        print(f"# sitemap unavailable: {e}",file=sys.stderr)
    return urls

CLAIM_RE=re.compile(r".{0,40}(\d+[%+]?|\d+\s*(klanten|clients|projecten|projects|jaren|years)|gemaakt voor|trusted by|resultaten|within \d+).{0,60}",re.I)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("--out",required=True); ap.add_argument("--max",type=int,default=50)
    a=ap.parse_args()
    base=a.base.rstrip("/")+"/"
    urls=sitemap_urls(base) or [base]
    urls=[u for u in dict.fromkeys(urls)][:a.max]
    pages=[]; claims=[]
    for u in urls:
        try: html=fetch(u)
        except Exception as e:
            print(f"# skip {u}: {e}",file=sys.stderr); continue
        p=P(); p.feed(html)
        page={"url":u,"title":p.title,"meta":p.meta,"headings":p.headings,
              "blocks":p.blocks,"ctas":p.ctas,"images":p.images}
        pages.append(page)
        for b in p.blocks+p.meta.split(". "):
            for m in CLAIM_RE.findall(b) and [b]:
                claims.append({"text":b[:220],"page":u,"status":"UNVERIFIED"})
    import os; os.makedirs(a.out,exist_ok=True)
    inv={"base":base,"pages":pages,"claims":claims}
    json.dump(inv,open(f"{a.out}/content-inventory.json","w"),indent=2,ensure_ascii=False)
    md=[f"# Content inventory — {base}\n",f"Pages extracted: {len(pages)}\n"]
    for pg in pages:
        md.append(f"\n## {pg['url']}\n**Title:** {pg['title']}\n**Meta:** {pg['meta']}\n")
        for h in pg["headings"]: md.append(f"- {h['level']}: {h['text']}")
        md.append("\n### Body\n"+"\n\n".join(pg["blocks"]))
        md.append("\n### CTAs\n"+"\n".join(f"- {c['text']} → {c['href']}" for c in pg["ctas"]))
    md.append("\n## Claims (UNVERIFIED — confirm before rewriting)\n")
    md += [f"- [{c['page']}] {c['text']}" for c in claims] or ["- none detected"]
    open(f"{a.out}/content-inventory.md","w").write("\n".join(md))
    print(f"# {len(pages)} pages, {len(claims)} candidate claims -> {a.out}/content-inventory.md")

if __name__=="__main__":
    main()
