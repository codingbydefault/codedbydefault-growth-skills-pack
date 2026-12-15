#!/usr/bin/env python3
"""Render the owner dashboard (dashboard.md + dashboard.html) from ops data.

Reads growth-ops/<slug>/{state.json,pipeline.csv,social/schedule.csv,roster.json}
and optional brand-reference/<slug>/brand.json for brand colors. Stdlib only;
all data is escaped. Missing numbers are shown as N/A — not invented.
"""
import argparse, csv, html, json, sys, datetime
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


def counts_by_stage(rows):
    stages = ["new", "contacted", "replied", "meeting", "proposal", "won", "lost", "opted_out"]
    c = {s: 0 for s in stages}
    for r in rows:
        s = (r.get("stage") or "").strip().lower()
        if s in c:
            c[s] += 1
    return c


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ops", required=True)
    args = ap.parse_args(argv)
    ops = Path(args.ops).expanduser().resolve()
    ws = ops.parent.parent
    slug = ops.name

    state = load_json(ops / "state.json", {}) or {}
    roster = load_json(ops / "roster.json", {}) or {}
    pipeline = load_csv(ops / "pipeline.csv")
    schedule = load_csv(ops / "social" / "schedule.csv")
    brand = load_json(ws / "brand-reference" / slug / "brand.json", {}) or {}

    colors = brand.get("colors") or {}
    bg = colors.get("bg", "#0b1110")
    bg2 = colors.get("bg2", "#111917")
    accent = colors.get("accent", "#2dd4bf")
    text = colors.get("text", "#f4fbf9")
    muted = colors.get("muted", "#9ab5ae")
    brand_name = state.get("brand") or brand.get("business") or roster.get("brand") or slug

    today = datetime.date.today().isoformat()
    week_ahead = (datetime.date.today() + datetime.timedelta(days=7)).isoformat()
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    stage_counts = counts_by_stage(pipeline)
    due_followups = [
        r for r in pipeline
        if (r.get("stage") or "").lower() not in ("won", "lost", "opted_out")
        and (r.get("next_action_due") or "").strip()
        and (r.get("next_action_due") or "").strip() <= tomorrow
    ]
    upcoming = [
        r for r in schedule
        if (r.get("date") or "").strip() and today <= r["date"].strip() <= week_ahead
    ]
    upcoming.sort(key=lambda r: ((r.get("date") or ""), (r.get("time") or "")))
    approvals = state.get("approvals_pending") or []
    tasks = state.get("tomorrow_tasks") or []
    risks = state.get("risks") or []
    wscore = (state.get("scores") or {}).get("website") or {}
    sscore = (state.get("scores") or {}).get("social_audit") or {}
    website = state.get("website") or {}
    social = state.get("social") or {}
    logo = state.get("brand_logo") or {}

    def score_str(d):
        cur = d.get("current")
        if cur is None:
            return "N/A — not measured"
        before = d.get("before")
        return f"{cur}/100" + (f" (before {before}/100)" if before is not None else "")

    def social_str(d):
        cur = d.get("current")
        if cur is None:
            return "N/A — not measured"
        before = d.get("before")
        return f"{cur}/14" + (f" (before {before}/14)" if before is not None else "")

    # ---------- dashboard.md ----------
    md = [f"# Dashboard — {brand_name}", "",
          f"_Updated: {state.get('updated') or today} · Brand folder: `brand-reference/{slug}/` · Goal: {roster.get('goal') or 'not set'}_", "",
          "## KPI's",
          f"- Website score: {score_str(wscore)} · health: {website.get('health') or 'N/A'}",
          f"- Social audit: {social_str(sscore)} · status: {social.get('status') or 'N/A'} · cadence: {social.get('cadence') or 'N/A'}",
          "- Pipeline: " + " · ".join(f"{k} {v}" for k, v in stage_counts.items()),
          f"- Approvals waiting: {len(approvals)}",
          f"- Canonical logo: `{logo.get('primary') or 'not pinned'}` · sha256 `{(logo.get('sha256') or '')[:12] or '-'}` · updated {logo.get('updated') or '-'}",
          "", "## Social calendar (next 7 days)"]
    if upcoming:
        md.append("| Date | Time | Channel | Format | Pillar | Post | Status |")
        md.append("|---|---|---|---|---|---|---|")
        for r in upcoming:
            md.append(f"| {r.get('date','')} | {r.get('time','')} {r.get('tz','')} | {r.get('channel','')} | {r.get('format','')} | {r.get('pillar','')} | {r.get('post_id','')} | {r.get('status','')} |")
    else:
        md.append("- None scheduled in the next 7 days.")
    md += ["", "## Lead pipeline"]
    md.append("- " + " · ".join(f"{k}: {v}" for k, v in stage_counts.items()))
    if due_followups:
        md.append("| Lead | Company | Stage | Next action | Due |")
        md.append("|---|---|---|---|---|")
        for r in due_followups:
            md.append(f"| {r.get('lead_id','')} | {r.get('company','')} | {r.get('stage','')} | {r.get('next_action','')} | {r.get('next_action_due','')} |")
    else:
        md.append("- No follow-ups due today/tomorrow.")
    md += ["", "## Approvals waiting"]
    md += [f"- {a.get('id','')}: {a.get('title', a) if isinstance(a, dict) else a}" for a in approvals] or ["- None."]
    md += ["", "## Tasks for tomorrow"]
    md += [f"- {t}" for t in tasks] or ["- None logged yet."]
    md += ["", "## Risks / blockers"]
    md += [f"- {r}" for r in risks] or ["- None."]
    md += ["", "## Growth team roles"]
    for role in roster.get("roles") or []:
        md.append(f"- {role.get('id')}: {role.get('status','?')} · {role.get('mode','manual')} · {role.get('schedule','')}")
    md.append("")

    (ops / "dashboard.md").write_text("\n".join(md), encoding="utf-8")

    # ---------- dashboard.html ----------
    e = lambda s: html.escape(str(s if s is not None else ""))
    def rows(items, cols, empty):
        if not items:
            return f'<p class="muted">{e(empty)}</p>'
        th = "".join(f"<th>{e(c)}</th>" for c in cols)
        body = "".join("<tr>" + "".join(f"<td>{e(i.get(c,''))}</td>" for c in cols) + "</tr>" for i in items)
        return f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"

    approval_items = "\n".join(
        f"<li>{e(a.get('id',''))}: {e(a.get('title', a) if isinstance(a, dict) else a)}</li>" for a in approvals
    ) or '<li class="muted">None</li>'
    task_items = "\n".join(f"<li>{e(t)}</li>" for t in tasks) or '<li class="muted">None logged yet</li>'
    risk_items = "\n".join(f"<li>{e(r)}</li>" for r in risks) or '<li class="muted">None</li>'
    role_items = "\n".join(
        f"<li><strong>{e(r.get('id'))}</strong> — {e(r.get('status','?'))} · {e(r.get('mode','manual'))} · {e(r.get('schedule',''))}</li>"
        for r in (roster.get("roles") or [])
    )
    due_rows = rows(due_followups, ["lead_id", "company", "stage", "next_action", "next_action_due"],
                    "No follow-ups due today/tomorrow.")
    sched_rows = rows(upcoming, ["date", "time", "tz", "channel", "format", "pillar", "post_id", "status"],
                      "None scheduled in the next 7 days.")
    page = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard — {e(brand_name)}</title>
<style>
:root {{ --bg: {e(bg)}; --bg2: {e(bg2)}; --accent: {e(accent)}; --text: {e(text)}; --muted: {e(muted)}; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font-family: system-ui, -apple-system, "Segoe UI", sans-serif; line-height: 1.5; }}
main {{ max-width: 1080px; margin: 0 auto; padding: 32px 20px 64px; }}
header {{ border-bottom: 2px solid var(--accent); padding-bottom: 16px; margin-bottom: 24px; }}
h1 {{ margin: 0 0 4px; font-size: 32px; }}
h2 {{ margin: 32px 0 12px; font-size: 20px; color: var(--accent); }}
.muted {{ color: var(--muted); }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; }}
.card {{ background: var(--bg2); border: 1px solid color-mix(in srgb, var(--muted) 30%, transparent); border-radius: 12px; padding: 16px; }}
.card .label {{ color: var(--muted); font-size: 13px; text-transform: uppercase; letter-spacing: .06em; }}
.card .value {{ font-size: 24px; font-weight: 700; margin-top: 6px; }}
table {{ width: 100%; border-collapse: collapse; background: var(--bg2); border-radius: 10px; overflow: hidden; }}
th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid color-mix(in srgb, var(--muted) 20%, transparent); font-size: 14px; }}
th {{ color: var(--muted); font-weight: 600; }}
ul {{ margin: 8px 0; padding-left: 20px; }}
footer {{ margin-top: 40px; color: var(--muted); font-size: 13px; }}
</style>
</head>
<body>
<main>
<header>
  <h1>Dashboard — {e(brand_name)}</h1>
  <div class="muted">Updated {e(state.get('updated') or today)} · Brand folder <code>brand-reference/{e(slug)}/</code> · Goal: {e(roster.get('goal') or 'not set')}</div>
</header>

<section class="grid" aria-label="KPI's">
  <div class="card"><div class="label">Website score</div><div class="value">{e(score_str(wscore))}</div></div>
  <div class="card"><div class="label">Social audit</div><div class="value">{e(social_str(sscore))}</div></div>
  <div class="card"><div class="label">Leads in pipeline</div><div class="value">{e(len(pipeline))}</div></div>
  <div class="card"><div class="label">Won / proposals</div><div class="value">{e(stage_counts['won'])} / {e(stage_counts['proposal'])}</div></div>
  <div class="card"><div class="label">Approvals waiting</div><div class="value">{e(len(approvals))}</div></div>
  <div class="card"><div class="label">Canonical logo</div><div class="value" style="font-size:14px">{e(logo.get('primary') or 'not pinned')}<br><span class="muted">sha256 {e((logo.get('sha256') or '-')[:12])} · {e(logo.get('updated') or '-')}</span></div></div>
</section>

<section>
<h2>Website</h2>
<p>Status: {e(website.get('status') or 'N/A')} · Health: {e(website.get('health') or 'N/A')}</p>
</section>

<section>
<h2>Social calendar — next 7 days</h2>
{sched_rows}
</section>

<section>
<h2>Lead pipeline</h2>
<p>{e(' · '.join(f'{k}: {v}' for k, v in stage_counts.items()))}</p>
{due_rows}
</section>

<section>
<h2>Approvals waiting</h2>
<ul>{approval_items}</ul>
</section>

<section>
<h2>Tasks for tomorrow</h2>
<ul>{task_items}</ul>
</section>

<section>
<h2>Risks / blockers</h2>
<ul>{risk_items}</ul>
</section>

<section>
<h2>Growth team roles</h2>
<ul>{role_items}</ul>
</section>

<footer>Generated from state.json, pipeline.csv, schedule.csv and roster.json — only logged data; missing values are shown as N/A.</footer>
</main>
</body>
</html>
"""
    (ops / "dashboard.html").write_text(page, encoding="utf-8")
    state["last_dashboard"] = today
    (ops / "state.json").write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK {ops / 'dashboard.md'}")
    print(f"OK {ops / 'dashboard.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
