#!/usr/bin/env python3
"""output-qa.py — mechanical output gate for the Growth Skills Pack.

Checks what can be checked without taste:
  text files: banned AI-slop filler, placeholder/lorem/TODO leakage,
              invented-metric patterns (bare "%" claims without a source note)
  images:     readable PNG/JPEG, minimum size, optional aspect-ratio target
              (e.g. --aspect 9:16 for vertical video frames / story assets)
  html files: placeholder leakage, missing lang attribute

Usage:
  python3 tools/output-qa.py FILE [FILE ...] [--aspect 9:16] [--min-width 1080]
Exit code 1 if any check fails. Stdlib only.
"""
import re, struct, sys
from pathlib import Path

BANNED_PHRASES = [
    "excited to share", "game-changer", "game changer", "cutting-edge",
    "in today's rapidly evolving", "in todays rapidly evolving",
    "unlock the power", "supercharge", "delve into", "tapestry of",
    "lies at the intersection", "when it comes to", "it's important to note",
    "it is important to note", "in conclusion,", "moreover,",
]
PLACEHOLDERS = ["lorem ipsum", "TODO", "FIXME", "XXX", "[insert", "placeholder text"]
METRIC_RE = re.compile(r"\b\d+(\.\d+)?\s?(%|x)\b")

def image_size(p: Path):
    data = p.read_bytes()[:32]
    if data.startswith(b"\x89PNG"):
        w, h = struct.unpack(">II", p.read_bytes()[16:24])
        return w, h
    if data[:2] == b"\xff\xd8":  # JPEG: scan for SOF0 marker
        buf = p.read_bytes()
        i = 2
        while i < len(buf) - 9:
            if buf[i] != 0xFF:
                i += 1; continue
            marker = buf[i + 1]
            if marker in (0xC0, 0xC2):
                h, w = struct.unpack(">HH", buf[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", buf[i + 2:i + 4])[0]
    return None

def parse_aspect(s):
    a, b = s.split(":")
    return int(a), int(b)

def check(path, aspect=None, min_width=0):
    problems = []
    if not path.exists():
        return [f"{path}: missing"]
    text = None
    if path.suffix.lower() in (".md", ".txt", ".html", ".htm"):
        text = path.read_text(errors="ignore")
        low = text.lower()
        for phrase in BANNED_PHRASES:
            if phrase in low:
                problems.append(f"{path}: banned slop phrase '{phrase}'")
        for ph in PLACEHOLDERS:
            if ph.lower() in low:
                problems.append(f"{path}: placeholder leakage '{ph}'")
        if path.suffix.lower() in (".html", ".htm") and "<html" in low and "lang=" not in low:
            problems.append(f"{path}: <html> without lang attribute")
        # bare invented-metric smell: %/x claim with no source nearby
        for m in METRIC_RE.finditer(text):
            window = text[max(0, m.start()-120): m.end()+120].lower()
            if not any(k in window for k in ("source", "bron", "according", "volgens", "[n")):
                problems.append(f"{path}: unsourced metric claim '{m.group(0)}' (add source or remove)")
                break
    if path.suffix.lower() in (".png", ".jpg", ".jpeg"):
        size = image_size(path)
        if not size:
            problems.append(f"{path}: unreadable image header")
        else:
            w, h = size
            if min_width and w < min_width:
                problems.append(f"{path}: width {w}px < min {min_width}px")
            if aspect:
                aw, ah = aspect
                if abs(w / h - aw / ah) > 0.02:
                    problems.append(f"{path}: aspect {w}x{h} != {aw}:{ah}")
    return problems

def main(argv):
    aspect, min_width, files = None, 0, []
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--aspect":
            aspect = parse_aspect(argv[i + 1]); i += 2
        elif a == "--min-width":
            min_width = int(argv[i + 1]); i += 2
        elif a in ("-h", "--help"):
            print(__doc__); return 0
        else:
            files.append(Path(a)); i += 1
    if not files:
        print(__doc__); return 2
    all_problems = []
    for f in files:
        probs = check(f, aspect, min_width)
        print(f"{'FAIL' if probs else 'PASS'}  {f}")
        all_problems.extend(probs)
    for p in all_problems:
        print(f"  - {p}")
    print(f"\n{len(all_problems)} problem(s)" if all_problems else "\nall output-QA checks passed")
    return 1 if all_problems else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
