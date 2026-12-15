#!/usr/bin/env python3
"""Stdlib integration tests for the pack's helper scripts (no network)."""
import csv
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


class BrandGuardTests(unittest.TestCase):
    def test_pin_check_and_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            bdir = ws / "brand-reference" / "acme"
            (bdir / "logo").mkdir(parents=True)
            shutil.copy(ROOT / "brand-reference/codedbydefault/logo/cbd-mint-logo.png", bdir / "logo/logo.png")
            (bdir / "brand.json").write_text(json.dumps({"business": "Acme"}), encoding="utf-8")

            p = run([sys.executable, str(TOOLS / "brand_guard.py"), "pin",
                     "--brand-reference", str(ws / "brand-reference"), "--slug", "acme",
                     "--logo", "logo/logo.png", "--date", "2026-12-15"])
            self.assertEqual(p.returncode, 0, p.stderr)

            p = run([sys.executable, str(TOOLS / "brand_guard.py"), "check",
                     "--brand-reference", str(ws / "brand-reference"), "--slug", "acme"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("PASS", p.stdout)

            # changing the file on disk must fail the hash check until re-pinned
            (bdir / "logo/logo.png").write_bytes(b"not the same bytes")
            p = run([sys.executable, str(TOOLS / "brand_guard.py"), "check",
                     "--brand-reference", str(ws / "brand-reference"), "--slug", "acme"])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("FAIL", p.stdout)


class ExtractorTests(unittest.TestCase):
    FIXTURE = """<!doctype html><html><head><title>Acme Services</title>
<meta name="description" content="Cleaning for offices."></head><body>
<nav><a href="/">Home</a></nav>
<h1>Cleaning that shows up on time</h1>
<p>Trusted by 50+ clients across Zeeland.</p>
<a href="/contact" class="btn-primary">Get a quote</a>
<a href="#pricing">See pricing</a>
<form action="/api/lead" method="post">
  <input name="email" type="email"><textarea name="message"></textarea>
  <input type="hidden" name="source" value="hero">
</form>
<button type="submit">Send request</button>
</body></html>"""

    def test_extract_ctas_forms_and_claims(self):
        with tempfile.TemporaryDirectory() as td:
            site = Path(td) / "site"
            site.mkdir()
            (site / "index.html").write_text(self.FIXTURE, encoding="utf-8")
            out = Path(td) / "inv"
            handler = partial(SimpleHTTPRequestHandler, directory=str(site))
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            t = Thread(target=httpd.serve_forever, daemon=True)
            t.start()
            try:
                port = httpd.server_address[1]
                p = run([sys.executable, str(ROOT / "skills/website-copy-extractor/scripts/extract.py"),
                         f"http://127.0.0.1:{port}/", "--out", str(out)])
            finally:
                httpd.shutdown()
                httpd.server_close()
            self.assertEqual(p.returncode, 0, p.stderr)
            inv = json.loads((out / "content-inventory.json").read_text(encoding="utf-8"))
            self.assertEqual(len(inv["pages"]), 1)
            page = inv["pages"][0]
            ctas = {c["text"]: c for c in page["ctas"]}
            self.assertIn("Get a quote", ctas)
            self.assertEqual(ctas["Get a quote"]["href"], "/contact")
            self.assertIn("See pricing", ctas)
            self.assertTrue(ctas["See pricing"]["anchor_only"])
            self.assertIn("Send request", ctas)
            self.assertTrue(page["forms"], "form should be captured")
            form = page["forms"][0]
            self.assertEqual(form["action"], "/api/lead")
            self.assertEqual(form["method"], "post")
            fields = {f["name"] for f in form["fields"]}
            self.assertTrue({"email", "message", "source"}.issubset(fields), fields)
            self.assertTrue(any("50+" in c["text"] or "Trusted by" in c["text"] for c in inv["claims"]))
            md = (out / "content-inventory.md").read_text(encoding="utf-8")
            self.assertIn("CTAs", md)
            self.assertIn("Forms", md)


@unittest.skipUnless(shutil.which("rsvg-convert"), "rsvg-convert not installed")
class RenderTests(unittest.TestCase):
    BRAND = ROOT / "brand-reference/codedbydefault/brand.json"

    def _render(self, out, *extra):
        base = [sys.executable, str(ROOT / "skills/social-template-builder/scripts/render.py"),
                "--brand", str(self.BRAND), "--out", str(out), *extra]
        return run(base)

    def test_all_archetypes_and_formats(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            cases = [
                ("hook", ["--kicker", "STOP", "--lines", "LESS <ADMIN>|MORE WORK", "--sub", "Plain words & real proof."]),
                ("teach", ["--lines", "3 FIXES", "--items", "Quotes in 1 click|Auto follow-up|One dashboard"]),
                ("proof", ["--lines", "LIVE IN 60s", "--zone-text", "Real screen recording frame"]),
                ("offer", ["--lines", "AUDIT YOUR FLOW", "--cta", 'DM "AUDIT"']),
                ("quote", ["--lines", "WE SHIP WHAT|WE PROMISE.", "--quote-by", "Founder"]),
                ("beforeafter", ["--lines", "FROM CHAOS|TO ONE FLOW", "--before", "Quote in Word", "--after", "Quote in 1 click"]),
            ]
            for layout, extra in cases:
                out = td / f"{layout}.png"
                p = self._render(out, "--layout", layout, *extra)
                self.assertEqual(p.returncode, 0, f"{layout}: {p.stderr}\n{p.stdout}")
                self.assertTrue(out.is_file())
                self.assertEqual(out.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                svg = out.with_suffix(".svg").read_text(encoding="utf-8")
                ET.fromstring(svg)  # valid XML, even with <, &, quotes in copy
                w, h = struct.unpack(">II", out.read_bytes()[16:24])
                self.assertEqual((w, h), (1080, 1350), layout)
                self.assertNotIn("#0d1a17", svg.lower())
                self.assertNotIn("#06231e", svg.lower())

            # square + story sizes
            for fmt, size in (("square", (1080, 1080)), ("story", (1080, 1920))):
                out = td / f"hook-{fmt}.png"
                p = self._render(out, "--layout", "hook", "--format", fmt, "--lines", "TEST LINE")
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(struct.unpack(">II", out.read_bytes()[16:24]), size)

    def test_refuses_missing_or_tampered_logo(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            shutil.copytree(ROOT / "brand-reference/codedbydefault", td / "brand")
            brand_json = td / "brand/brand.json"
            data = json.loads(brand_json.read_text(encoding="utf-8"))
            logo = td / "brand" / data["logo"]["primary"]
            logo.write_bytes(b"tampered")
            p = run([sys.executable, str(ROOT / "skills/social-template-builder/scripts/render.py"),
                     "--brand", str(brand_json), "--layout", "hook",
                     "--lines", "TEST", "--out", str(td / "x.png")])
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("hash mismatch", (p.stdout + p.stderr).lower())


class GrowthTeamTests(unittest.TestCase):
    def test_init_check_and_ops_scripts(self):
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td)
            p = run([sys.executable, str(ROOT / "skills/growth-team/scripts/init_run.py"),
                     "--brand", "Acme Cleaning", "--url", "https://acme.example",
                     "--workspace", str(ws), "--date", "2026-12-15",
                     "--goal", "booked audits", "--hours", "2"])
            self.assertEqual(p.returncode, 0, p.stderr)

            brand_dir = ws / "brand-reference/acme-cleaning"
            run_dir = ws / "growth-runs/acme-cleaning-2026-12-15"
            ops_dir = ws / "growth-ops/acme-cleaning"
            self.assertTrue((brand_dir / "brand.json").is_file())
            self.assertTrue((run_dir / "run.json").is_file())
            self.assertTrue((ops_dir / "roster.json").is_file())
            self.assertTrue((ops_dir / "agents/lead-outreach.md").is_file())
            # init must never overwrite curated brand tokens
            original = (brand_dir / "brand.json").read_text(encoding="utf-8")
            run([sys.executable, str(ROOT / "skills/growth-team/scripts/init_run.py"),
                 "--brand", "Acme Cleaning", "--workspace", str(ws), "--date", "2026-12-15"])
            self.assertEqual(original, (brand_dir / "brand.json").read_text(encoding="utf-8"))

            # pin a logo in the workspace brand folder
            shutil.copy(ROOT / "brand-reference/codedbydefault/logo/cbd-mint-logo.png",
                        brand_dir / "logo/logo.png")
            p = run([sys.executable, str(TOOLS / "brand_guard.py"), "pin",
                     "--brand-reference", str(ws / "brand-reference"), "--slug", "acme-cleaning",
                     "--logo", "logo/logo.png", "--date", "2026-12-15"])
            self.assertEqual(p.returncode, 0, p.stderr)

            # check fails before artifacts exist
            p = run([sys.executable, str(ROOT / "skills/growth-team/scripts/check_run.py"),
                     "--run", str(run_dir)])
            self.assertNotEqual(p.returncode, 0)

            # build minimal valid artifacts
            (brand_dir / "voice-profile.md").write_text("# Voice\nPlain, friendly.\n", encoding="utf-8")
            wdir = run_dir / "website"
            for name in ("scorecard-before.md", "copy-v2.md", "upgrade-plan.md", "scorecard-after.md"):
                (wdir / name).write_text(f"# {name}\n", encoding="utf-8")
            (wdir / "delivery-report.md").write_text("# Delivery\nNOT_APPLIED — repo not accessible.\n", encoding="utf-8")
            sdir = run_dir / "social"
            (sdir / "audit.md").write_text("# Audit\n", encoding="utf-8")
            (sdir / "strategy.md").write_text("# Strategy\n", encoding="utf-8")
            with open(sdir / "schedule.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["date", "time", "tz", "channel", "format", "pillar", "post_id", "asset", "caption", "status"])
                w.writerow(["2026-12-16", "09:00", "Europe/Amsterdam", "instagram", "feed", "teach", "p1",
                            "asset.png", "caption", "READY_FOR_APPROVAL"])
            post = sdir / "posts/2026-12-16-0900-p1"
            post.mkdir(parents=True)
            shutil.copy(ROOT / "brand-reference/codedbydefault/logo/cbd-mint-logo.png", post / "asset.png")
            (post / "caption.md").write_text("# Caption\nHello.\n", encoding="utf-8")
            (post / "meta.json").write_text(json.dumps({"post_id": "p1", "status": "READY_FOR_APPROVAL"}), encoding="utf-8")
            (run_dir / "qa/qa-results.txt").write_text("PASS output-qa asset.png\nPASS brand_guard\n", encoding="utf-8")
            (run_dir / "report.md").write_text(
                "# Takeover report\nApproval block A1/A2. Website before/after. Social schedule. QA PASS.\n",
                encoding="utf-8")
            rj = run_dir / "run.json"
            data = json.loads(rj.read_text(encoding="utf-8"))
            data["status"] = "awaiting-approval"
            rj.write_text(json.dumps(data, indent=2), encoding="utf-8")

            p = run([sys.executable, str(ROOT / "skills/growth-team/scripts/check_run.py"),
                     "--run", str(run_dir)])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

            p = run([sys.executable, str(ROOT / "skills/growth-team/scripts/check_run.py"),
                     "--run", str(run_dir), "--require-approval"])
            self.assertNotEqual(p.returncode, 0)

            data["approvals"]["website_deploy"] = True
            data["approvals"]["social_publish"] = True
            data["approvals"]["approved_by"] = "Founder"
            data["approvals"]["approved_at"] = "2026-12-15"
            data["status"] = "delivered"
            rj.write_text(json.dumps(data, indent=2), encoding="utf-8")
            p = run([sys.executable, str(ROOT / "skills/growth-team/scripts/check_run.py"),
                     "--run", str(run_dir), "--require-approval"])
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

            # daily brief + dashboard
            with open(ops_dir / "pipeline.csv", "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["L1", "Office BV", "Jan", "jan@example.com", "https://src.example",
                            "8", "contacted", "Follow up", "2026-12-16", "2026-12-15", "sourced"])
            p = run([sys.executable, str(ROOT / "skills/growth-team/scripts/daily_brief.py"),
                     "--ops", str(ops_dir), "--date", "2026-12-15"])
            self.assertEqual(p.returncode, 0, p.stderr)
            brief = (ops_dir / "daily/2026-12-15.md").read_text(encoding="utf-8")
            self.assertIn("Status", brief)
            self.assertIn("Tasks for tomorrow", brief)
            self.assertIn("2026-12-16", brief)
            html = (ops_dir / "dashboard.html").read_text(encoding="utf-8")
            self.assertIn('lang="nl"', html)
            self.assertIn("Acme Cleaning", html)
            self.assertTrue((ops_dir / "dashboard.md").is_file())


if __name__ == "__main__":
    unittest.main()
