#!/usr/bin/env python3
"""Generate the daily brief (status + tasks for tomorrow) and refresh dashboard.

Reads growth-ops/<slug>/{state.json,pipeline.csv,social/schedule.csv}, writes
growth-ops/<slug>/daily/<date>.md, updates state.json last_brief/last_dashboard,
and calls render_dashboard.py. Only logged data is shown; missing data is
N/A — not measured. Stdlib only.
"""
import argparse, csv, json, subprocess, sys, datetime
from pathlib import Path


def load_json(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return default


def load_csv(p):
    try:
        with open(p, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ops", required=True)
    ap.add_argument("--date", default="")
    args = ap.parse_args(argv)
    ops = Path(args.ops).expanduser().resolve()
    today_s = args.date or datetime.date.today().isoformat()
    today = datetime.date.fromisoformat(today_s)
    tomorrow = (today + datetime.timedelta(days=1)).isoformat()

    state_path = ops / "state.json"
    state = load_json(state_path, {}) or {}
    pipeline = load_csv(ops / "pipeline.csv")
    schedule = load_csv(ops / "social" / "schedule.csv")

    stages = ["new", "contacted", "replied", "meeting", "proposal", "won", "lost", "opted_out"]
    counts = {s: 0 for s in stages}
    for r in pipeline:
        s = (r.get("stage") or "").strip().lower()
        if s in counts:
            counts[s] += 1

    followups = [r for r in pipeline if (r.get("stage") or "").lower() not in ("won", "lost", "opted_out")
                 and (r.get("next_action_due") or "").strip()]
    due_status = [r for r in followups if r["next_action_due"].strip() <= today_s]
    due_tomorrow = [r for r in followups if r["next_action_due"].strip() == tomorrow]
    today_posts = [r for r in schedule if (r.get("date") or "").strip() == today_s]
    tomorrow_posts = [r for r in schedule if (r.get("date") or "").strip() == tomorrow]

    wscore = (state.get("scores") or {}).get("website") or {}
    sscore = (state.get("scores") or {}).get("social_audit") or {}
    website = state.get("website") or {}
    social = state.get("social") or {}
    logo = state.get("brand_logo") or {}
    approvals = state.get("approvals_pending") or []
    risks = state.get("risks") or []
    tasks = state.get("tomorrow_tasks") or []

    def score_line(d, denom):
        if d.get("current") is None:
            return "N/A — not measured"
        b = d.get("before")
        return f"{d['current']}/{denom}" + (f" (before {b}/{denom})" if b is not None else "")

    lines = [
        f"# Daily brief — {state.get('brand') or ops.name} — {today_s}",
        "",
        "_Generated from state.json, pipeline.csv and schedule.csv — only logged data._",
        "",
        "## Stand van zaken / Status",
        f"- Website score: {score_line(wscore, 100)} · health: {website.get('health') or 'N/A'} · status: {website.get('status') or 'N/A'}",
        f"- Social: audit {score_line(sscore, 14)} · status: {social.get('status') or 'N/A'} · cadence: {social.get('cadence') or 'N/A'}",
        f"- Canonical logo: `{logo.get('primary') or 'not pinned'}` · sha256 `{(logo.get('sha256') or '-')[:12]}` · updated {logo.get('updated') or '-'}",
        "- Pipeline: " + " · ".join(f"{k} {v}" for k, v in counts.items()),
        f"- Follow-ups due today/overdue: {len(due_status)}" + ("" if not due_status else " — " + "; ".join(f"{r.get('lead_id','?')} {r.get('company','')} ({r.get('next_action','')})" for r in due_status)),
        f"- Social posts today: {len(today_posts)}" + ("" if not today_posts else " — " + "; ".join(f"{r.get('time','')} {r.get('channel','')} {r.get('post_id','')} [{r.get('status','')}]" for r in today_posts)),
        f"- Approvals waiting: {len(approvals)}" + ("" if not approvals else " — " + "; ".join((str(a.get('id', '')) + ': ' + str(a.get('title', ''))) if isinstance(a, dict) else str(a) for a in approvals)),
        "- Risks / blockers: " + ("; ".join(str(r) for r in risks) if risks else "none logged"),
        "",
        f"## Taken voor morgen / Tasks for tomorrow ({tomorrow})",
    ]
    task_lines = []
    for t in tasks:
        task_lines.append(str(t))
    for r in due_tomorrow:
        task_lines.append(f"Follow up {r.get('lead_id','?')} — {r.get('company','')}: {r.get('next_action','')} (due {r.get('next_action_due','')})")
    for r in tomorrow_posts:
        task_lines.append(f"Post {r.get('time','')} {r.get('tz','')} · {r.get('channel','')} · {r.get('format','')} · {r.get('post_id','')} [{r.get('status','')}]")
    for a in approvals:
        task_lines.append("Await approval: " + (f"{a.get('id','')} — {a.get('title','')}" if isinstance(a, dict) else str(a)))
    if task_lines:
        for i, t in enumerate(dict.fromkeys(task_lines), 1):
            lines.append(f"{i}. {t}")
    else:
        lines.append("- No tasks logged for tomorrow yet — add them to state.json `tomorrow_tasks`.")

    lines += [
        "",
        f"_Next brief: run again for {tomorrow} after updating state/pipeline/schedule._",
        "",
    ]
    daily_dir = ops / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    out = daily_dir / f"{today_s}.md"
    out.write_text("\n".join(lines), encoding="utf-8")

    state["last_brief"] = today_s
    state.setdefault("updated", today_s)
    state["updated"] = today_s
    state["tomorrow_tasks"] = list(dict.fromkeys(task_lines))
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    render = Path(__file__).with_name("render_dashboard.py")
    if render.is_file():
        subprocess.run([sys.executable, str(render), "--ops", str(ops)], check=False)
    print(f"OK {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
