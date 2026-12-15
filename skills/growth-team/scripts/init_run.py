#!/usr/bin/env python3
"""Scaffold a Growth Team takeover run + standing brand ops workspace.

Creates:
  brand-reference/<slug>/          (brand.json only if missing, logo/, references/, website/)
  growth-runs/<slug>-<YYYY-MM-DD>/ (run.json, report.md, website/, social/, qa/, handoff/)
  growth-ops/<slug>/               (roster, pipeline.csv, state.json, agents/, daily/, ...)

Idempotent: existing files are never overwritten. Stdlib only.
"""
import argparse, json, re, shutil, subprocess, sys, datetime
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
PACK_ROOT = SKILL_DIR.parent.parent

TEMPLATE_BRAND = {
    "business": "REPLACE_ME",
    "handle": "@replace.me",
    "logo_text": "REPLACE_ME",
    "colors": {"bg": "#0A0F0E", "bg2": "#0D1512", "accent": "#2DD4BF", "text": "#F4FBF9", "muted": "#8FB5AD"},
    "fonts": {"head": "Noto Sans Black", "body": "Noto Sans"},
    "size": {"w": 1080, "h": 1350},
    "image": {
        "ratios": {"feed": "4:5 1080x1350", "square": "1:1 1080x1080", "story": "9:16 1080x1920"},
        "style": "clean modern, minimal, negative space",
    },
    "video": {
        "aspect": "9:16", "w": 1080, "h": 1920, "fps": 30,
        "caption_style": "bold bottom-center, brand accent highlight",
        "intro": "1s logo sting (optional)", "outro": "handle card",
    },
    "voice": "language + tone in one line",
}

PIPELINE_HEADER = "lead_id,company,contact_name,contact_email,source,signal_score,stage,next_action,next_action_due,last_contact,notes\n"
SCHEDULE_HEADER = "date,time,tz,channel,format,pillar,post_id,asset,caption,status\n"


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "brand"


def ensure_dir(p):
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_if_missing(path, text):
    if not path.exists():
        path.write_text(text, encoding="utf-8")
        return True
    return False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", required=True)
    ap.add_argument("--url", default="")
    ap.add_argument("--workspace", default=".")
    ap.add_argument("--slug")
    ap.add_argument("--handle", default="")
    ap.add_argument("--repo", default="")
    ap.add_argument("--language", default="nl")
    ap.add_argument("--hours", default="")
    ap.add_argument("--goal", default="")
    ap.add_argument("--approval-contact", default="founder")
    ap.add_argument("--date", default="")
    ap.add_argument("--timezone", default="Europe/Amsterdam")
    args = ap.parse_args(argv)

    ws = Path(args.workspace).expanduser().resolve()
    ws.mkdir(parents=True, exist_ok=True)
    slug = args.slug or slugify(args.brand)
    today = args.date or datetime.date.today().isoformat()
    handle = args.handle or ("@" + slugify(args.brand).replace("-", ""))

    # --- brand folder (durable source of truth) ---
    brand_dir = ensure_dir(ws / "brand-reference" / slug)
    for sub in ("logo", "references", "website", "website/live-inventory"):
        ensure_dir(brand_dir / sub)
    brand_json_path = brand_dir / "brand.json"
    if not brand_json_path.exists():
        source = None
        for cand in (ws / "brand-reference" / "_template-brand" / "brand.json",
                     PACK_ROOT / "brand-reference" / "_template-brand" / "brand.json"):
            if cand.is_file():
                source = cand
                break
        if source:
            brand = json.loads(source.read_text(encoding="utf-8"))
        else:
            brand = json.loads(json.dumps(TEMPLATE_BRAND))
        brand["business"] = args.brand
        brand["handle"] = handle
        brand["logo_text"] = args.brand
        if isinstance(brand.get("voice"), str) and "REPLACE_ME" in brand["voice"]:
            brand["voice"] = f"language: {args.language} — tone to set from voice-profile.md"
        brand["slug"] = slug
        brand["source"] = {"url": args.url, "created": today}
        brand_json_path.write_text(json.dumps(brand, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        brand_created = True
    else:
        brand_created = False
    write_if_missing(brand_dir / "logo" / "README.md",
                     "# Logo registry\n\nThe selected logo is pinned in `../brand.json` under `logo`\n(`primary`, `sha256`, `updated`). Pin/update with:\n\n```bash\npython3 tools/brand_guard.py pin --brand-reference brand-reference --slug " + slug + " --logo logo/<file>\npython3 tools/brand_guard.py check --brand-reference brand-reference --slug " + slug + "\n```\n")

    # --- takeover run ---
    run_rel = f"growth-runs/{slug}-{today}"
    run_dir = ws / run_rel
    for sub in ("website/screenshots", "social/posts", "social/templates", "qa", "handoff"):
        ensure_dir(run_dir / sub)

    report_path = run_dir / "report.md"
    if not report_path.exists():
        tpl = (SKILL_DIR / "references" / "report-template.md").read_text(encoding="utf-8")
        txt = (tpl.replace("{{BRAND}}", args.brand).replace("{{SLUG}}", slug)
                  .replace("{{DATE}}", today).replace("{{URL}}", args.url or "n/a")
                  .replace("{{RUN_DIR}}", run_rel).replace("{{APPROVAL_CONTACT}}", args.approval_contact))
        report_path.write_text(txt, encoding="utf-8")

    run_json_path = run_dir / "run.json"
    if not run_json_path.exists():
        run = {
            "schema": 1,
            "brand": args.brand,
            "slug": slug,
            "created": today,
            "updated": today,
            "status": "intake",
            "workspace": str(ws),
            "brand_reference": f"brand-reference/{slug}",
            "run_dir": run_rel,
            "ops_dir": f"growth-ops/{slug}",
            "inputs": {
                "url": args.url, "handle": handle, "repo": args.repo,
                "language": args.language, "hours": args.hours,
                "goal": args.goal, "approval_contact": args.approval_contact,
            },
            "capability_scan": {"skills": None, "agents": None, "tools": None},
            "phases": {
                "intake": "current", "brand-folder": "pending", "scored": "pending",
                "website-implemented": "pending", "social-implemented": "pending",
                "qa-passed": "pending", "awaiting-approval": "pending",
                "delivered": "pending", "ops-active": "pending",
            },
            "approvals": {
                "website_deploy": None, "social_publish": None, "outreach": None,
                "approved_by": None, "approved_at": None, "quote": None,
            },
            "artifacts": {},
        }
        run_json_path.write_text(json.dumps(run, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # --- standing ops workspace (growth team) ---
    ops_rel = f"growth-ops/{slug}"
    ops_dir = ws / ops_rel
    for sub in ("outreach/drafts", "outreach/approved", "outreach/sent", "outreach/replies",
                "outreach/proposals", "social", "website", "analytics", "daily", "agents"):
        ensure_dir(ops_dir / sub)
    for charter in sorted((SKILL_DIR / "agents").glob("*.md")):
        dest = ops_dir / "agents" / charter.name
        if not dest.exists():
            shutil.copyfile(charter, dest)

    roster_json = ops_dir / "roster.json"
    if not roster_json.exists():
        roster = {
            "schema": 1,
            "brand": args.brand,
            "slug": slug,
            "brand_reference": f"brand-reference/{slug}",
            "run_dir": run_rel,
            "goal": args.goal or "set in kickoff",
            "language": args.language,
            "approval_owner": args.approval_contact,
            "roles": [
                {"id": "social-media-manager", "charter": "agents/social-media-manager.md", "mode": "manual", "schedule": "Mon plan · post days · Sun analytics", "status": "ready"},
                {"id": "website-manager", "charter": "agents/website-manager.md", "mode": "manual", "schedule": "weekly health check · monthly scorecard", "status": "ready"},
                {"id": "lead-outreach", "charter": "agents/lead-outreach.md", "mode": "manual", "schedule": "daily lead batch + follow-ups due", "status": "ready"},
                {"id": "ops-dashboard", "charter": "agents/ops-dashboard.md", "mode": "manual", "schedule": "daily brief + dashboard refresh", "status": "ready"},
            ],
            "notifications": {
                "channel": None, "daily_time": "08:30", "timezone": args.timezone, "status": "not configured",
            },
        }
        roster_json.write_text(json.dumps(roster, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    write_if_missing(ops_dir / "roster.md", "\n".join([
        f"# Growth Team roster — {args.brand}",
        "",
        f"- Brand folder (single source of truth): `{ops_rel.rsplit('/', 1)[0].rsplit('/', 1)[0]}/brand-reference/{slug}/`",
        f"- Goal: {args.goal or 'set in kickoff'}",
        f"- Language: {args.language} · Capacity: {args.hours or 'n/a'} h/week",
        f"- Approval owner: {args.approval_contact}",
        "",
        "| Role | Charter | Schedule | Mode | Status |",
        "|---|---|---|---|---|",
        "| Social media manager | `agents/social-media-manager.md` | Mon plan · post days · Sun analytics | manual | ready |",
        "| Website manager | `agents/website-manager.md` | weekly health check · monthly scorecard | manual | ready |",
        "| Lead & outreach agent | `agents/lead-outreach.md` | daily lead batch + follow-ups due | manual | ready |",
        "| Ops & dashboard agent | `agents/ops-dashboard.md` | daily brief + dashboard refresh | manual | ready |",
        "",
        "Roles become active/scheduled via the host automation tool; record mode + schedule +",
        "notification channel in `roster.json` only after the job is verified.",
        "",
    ]))

    write_if_missing(ops_dir / "pipeline.csv", PIPELINE_HEADER)
    write_if_missing(ops_dir / "social" / "schedule.csv", SCHEDULE_HEADER)
    write_if_missing(ops_dir / "website" / "health.md", f"# Website health log — {args.brand}\n\n")
    write_if_missing(ops_dir / "website" / "score-history.csv", "date,score,notes\n")

    state_json = ops_dir / "state.json"
    if not state_json.exists():
        state = {
            "schema": 1,
            "brand": args.brand,
            "slug": slug,
            "updated": today,
            "brand_logo": {"primary": None, "sha256": None, "updated": None},
            "scores": {
                "website": {"before": None, "current": None, "target": None},
                "social_audit": {"before": None, "current": None},
            },
            "metrics": {},
            "website": {"status": "not started", "health": "not checked yet", "open_tasks": []},
            "social": {"status": "not started", "cadence": f"{args.hours} h/week" if args.hours else "set in kickoff", "next_post": None},
            "approvals_pending": [],
            "tomorrow_tasks": [],
            "risks": [],
            "last_brief": None,
            "last_dashboard": None,
            "last_notification": None,
        }
        state_json.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    write_if_missing(ops_dir / "README.md", "\n".join([
        f"# Growth ops — {args.brand}",
        "",
        "Standing workspace for the four Growth Team agents. All agents resolve",
        f"brand tokens and the canonical logo from `brand-reference/{slug}/` via",
        "`tools/brand_guard.py` — never from copies.",
        "",
        "Commands:",
        "```bash",
        f"python3 skills/growth-team/scripts/daily_brief.py --ops {ops_rel}",
        f"python3 skills/growth-team/scripts/render_dashboard.py --ops {ops_rel}",
        "```",
        "",
        "Daily automation (only after the job is verified in `roster.json`):",
        "```cron",
        f"30 8 * * * cd {ws} && python3 skills/growth-team/scripts/daily_brief.py --ops {ops_rel} >> {ops_rel}/daily/cron.log 2>&1",
        "```",
        "",
    ]))

    # initial dashboard (ignore failure; script prints why)
    render = Path(__file__).with_name("render_dashboard.py")
    if render.is_file():
        subprocess.run([sys.executable, str(render), "--ops", str(ops_dir)], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"brand folder:  brand-reference/{slug}/ ({'created' if brand_created else 'existing'})")
    print(f"run:           {run_rel}/  (report.md, run.json)")
    print(f"ops workspace: {ops_rel}/  (roster, pipeline.csv, state.json, dashboard, agents/)")
    print("next: pin the official logo -> python3 tools/brand_guard.py pin --brand-reference brand-reference --slug "
          f"{slug} --logo logo/<file>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
