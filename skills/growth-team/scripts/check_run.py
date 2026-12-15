#!/usr/bin/env python3
"""Deterministic completeness + approval gate for a Growth Team takeover run.

Usage:
  python3 check_run.py --run growth-runs/<slug>-<date> [--require-approval]

Checks brand folder + canonical logo hash (brand_guard), website artifacts,
social ready-to-post package, QA results (no FAIL lines), report, and approval
fields in run.json. Exit 1 if anything is missing or inconsistent.
"""
import argparse, csv, json, subprocess, sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
PACK_ROOT = SKILL_DIR.parent.parent
TOOL = PACK_ROOT / "tools" / "brand_guard.py"


def has_text(p):
    return p.is_file() and bool(p.read_text(encoding="utf-8", errors="ignore").strip())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", required=True)
    ap.add_argument("--require-approval", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    run_dir = Path(args.run).expanduser().resolve()
    failures, checks = [], []

    def check(label, ok, detail=""):
        checks.append({"check": label, "ok": bool(ok), "detail": detail})
        if not ok:
            failures.append(f"{label}{(' — ' + detail) if detail else ''}")

    run_json = run_dir / "run.json"
    run = None
    if run_json.is_file():
        try:
            run = json.loads(run_json.read_text(encoding="utf-8"))
            check("run.json valid", True)
        except Exception as e:
            check("run.json valid", False, str(e))
    else:
        check("run.json exists", False)
    if not isinstance(run, dict):
        run = {}

    slug = run.get("slug")
    ws = Path(run.get("workspace") or run_dir.parent.parent)
    check("run.json has brand + slug + status", bool(run.get("brand") and slug and run.get("status")),
          f"slug={slug} status={run.get('status')}")
    check("status is awaiting-approval or delivered",
          run.get("status") in ("awaiting-approval", "delivered"), f"status={run.get('status')}")

    # Brand folder + logo guard
    brand_dir = ws / "brand-reference" / str(slug or "")
    check("brand.json exists", (brand_dir / "brand.json").is_file(), str(brand_dir / "brand.json"))
    check("voice-profile.md exists", (brand_dir / "voice-profile.md").is_file())
    if slug and TOOL.is_file():
        p = subprocess.run([sys.executable, str(TOOL), "check", "--brand-reference", str(ws / "brand-reference"), "--slug", slug],
                           capture_output=True, text=True)
        check("brand_guard logo check", p.returncode == 0, (p.stdout + p.stderr).strip())
    elif slug:
        check("brand_guard.py available", False, str(TOOL))

    # Website artifacts
    wdir = run_dir / "website"
    for name in ("scorecard-before.md", "copy-v2.md", "upgrade-plan.md",
                 "delivery-report.md", "scorecard-after.md"):
        check(f"website/{name}", has_text(wdir / name))
    screenshots = list((wdir / "screenshots").glob("*.png")) + list((wdir / "screenshots").glob("*.jpg"))
    delivery = (wdir / "delivery-report.md").read_text(encoding="utf-8", errors="ignore") if (wdir / "delivery-report.md").is_file() else ""
    not_applied = "NOT_APPLIED" in delivery or "PARTIAL" in delivery
    check("website screenshots or NOT_APPLIED/PARTIAL evidence", bool(screenshots) or not_applied,
          f"{len(screenshots)} screenshot(s)")

    # Social package
    sdir = run_dir / "social"
    check("social/audit.md", has_text(sdir / "audit.md"))
    check("social/strategy.md", has_text(sdir / "strategy.md"))
    schedule = sdir / "schedule.csv"
    sched_ok = False
    if schedule.is_file():
        with open(schedule, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        sched_ok = len(rows) >= 1 and all(k in (rows[0] if rows else {}) for k in ("date", "time", "channel", "format", "post_id"))
    check("social/schedule.csv has dated rows", sched_ok)
    posts = []
    posts_dir = sdir / "posts"
    if posts_dir.is_dir():
        for d in sorted(posts_dir.iterdir()):
            if not d.is_dir():
                continue
            if not ((d / "caption.md").is_file() or (d / "caption.json").is_file()):
                continue
            assets = [p for p in d.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".mp4", ".mov")]
            meta = d / "meta.json"
            if assets and meta.is_file():
                try:
                    m = json.loads(meta.read_text(encoding="utf-8"))
                    if m.get("status") in ("READY_FOR_APPROVAL", "APPROVED", "PUBLISHED", "SCHEDULED"):
                        posts.append(d.name)
                except Exception:
                    pass
    check("social/posts/* have asset + caption + meta.json", len(posts) >= 1, f"{len(posts)} complete post package(s)")

    # QA evidence
    qa = run_dir / "qa" / "qa-results.txt"
    qa_ok = False
    qa_detail = "missing"
    if qa.is_file():
        txt = qa.read_text(encoding="utf-8", errors="ignore")
        bad_lines = [ln.strip() for ln in txt.splitlines() if ln.strip().upper().startswith("FAIL")]
        has_pass = any("PASS" in ln.upper() for ln in txt.splitlines())
        qa_ok = has_pass and not bad_lines
        qa_detail = f"{len(bad_lines)} FAIL line(s)" if bad_lines else ("PASS present" if has_pass else "no PASS lines")
    check("qa/qa-results.txt PASS and no FAIL", qa_ok, qa_detail)

    # Report
    rep = run_dir / "report.md"
    rep_txt = rep.read_text(encoding="utf-8", errors="ignore").lower() if rep.is_file() else ""
    required_words = ["approval", "website", "social", "qa"]
    missing_words = [w for w in required_words if w not in rep_txt]
    check("report.md has approval/website/social/QA sections", rep.is_file() and not missing_words,
          f"missing {missing_words}" if missing_words else "")

    # Approvals
    approvals = run.get("approvals") or {}
    check("approval record fields present (approved_by, approved_at)",
          "approved_by" in approvals and "approved_at" in approvals)
    if args.require_approval:
        check("website_deploy approved", approvals.get("website_deploy") is True, f"value={approvals.get('website_deploy')!r}")
        check("social_publish approved", approvals.get("social_publish") is True, f"value={approvals.get('social_publish')!r}")
        check("approved_by recorded", bool(approvals.get("approved_by")))
        check("approved_at recorded", bool(approvals.get("approved_at")))
    if run.get("status") == "delivered":
        check("status delivered has approver + timestamp",
              bool(approvals.get("approved_by")) and bool(approvals.get("approved_at")))

    if args.json:
        print(json.dumps({"ok": not failures, "checks": checks, "failures": failures}, indent=2, ensure_ascii=False))
    else:
        for c in checks:
            print(f"{'PASS' if c['ok'] else 'FAIL'}  {c['check']}" + (f" — {c['detail']}" if (c['detail'] and not c['ok']) else ""))
        print(f"\n{'all checks passed' if not failures else str(len(failures)) + ' check(s) failed'}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
