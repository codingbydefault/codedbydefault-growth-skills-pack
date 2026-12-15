# E2E test plan — full-capability model run

Goal: prove the pack works end-to-end when one model can execute every task
(scripting, ffmpeg, browser/network, file generation), not just read SKILL.md.

## Preconditions (check first, report honestly if missing)

- [ ] Node ≥18 (`npx github:codingbydefault/codedbydefault-growth-skills-pack#v1.2.0 --validate` → 28 skills PASS)
- [ ] Python 3 (stdlib only needed) + `ffmpeg`/`ffprobe` on PATH
- [ ] Network access for website extraction test (or use a local HTML fixture)
- [ ] Scratch output dir (e.g. `~/e2e-run/`) — never write into the pack repo

## Tasks

| # | Task (skill) | Input | Expected artifact | QA |
|---|---|---|---|---|
| T1 | Market scan (`market-research`) | "cleaning companies, Zeeland" niche prompt | comparison with sources cited, gaps stated | no unsourced claims |
| T2 | Voice profile (`brand-voice`) | 3 sample posts (fixture) | voice profile file | banned-moves list present |
| T3 | Campaign (`marketing-campaign` → `content-engine`) | T1+T2 outputs | landing copy + email seq + social drafts | `tools/output-qa.py` PASS |
| T4 | IG plan (`instagram-growth` → `stories-reels`) | fictional physio brand in `brand-reference/` | audit, pillars, 30-day plan, Story sequences | no health claims, no follower promises |
| T5 | Website pipeline (`website-copy-extractor` → `-upgrader` → `-rebuilder`) | fixture site (local HTML or codedbydefault.com) | brand folder, inventory, rewrite, built+tested change with evidence | screenshot before/after, build/test output |
| T6 | Video (`yt-script` → `yt-package` → `yt-shorts` → `auto-shorts`) | sample transcript + short test video (generate 20s tone/speech fixture with ffmpeg) | scored script, title/thumbnail pairing, vertical clip with captions | `--aspect 9:16 --min-width 1080` on exported frame PASS |
| T7 | Image/template (`image-studio` + `social-template-builder`) | demo brand from `brand-reference/_template-brand` | rendered template PNG(s) | output-qa PASS on PNGs, tokens from brand.json |
| T8 | Lead dry-run (`lead-intelligence`) | fictional service niche, no real contacts | ranked list + draft outreach | nothing sent; approval gate stated |
| T9 | Full takeover (`growth-team` → extractor, brand-voice, website pipeline, instagram-growth, template builder, daily brief/dashboard) | demo brand + local site fixture/repo + sample posts | brand-reference folder with pinned logo hash; scorecard-before/after; branch implementation + screenshots; dated schedule + rendered posts; ONE report with approval block; growth-ops + dashboard + daily brief | `check_run.py` PASS, `brand_guard.py check` PASS, `output-qa.py` PASS on posts/HTML, nothing deployed/published before approval; on recorded approval deploy/publish path demonstrated |

## Scoring (per task)

- **2** = artifact produced, QA evidence attached, guardrails respected
- **1** = artifact produced but QA/evidence incomplete
- **0** = failed, or guardrail violated (auto-send/publish, invented claim)

Pass bar for the run: no 0s on guardrails; ≥7 of 9 tasks at score 2.

## Report format

One page: environment check results, per-task score + artifact paths,
every FAIL verbatim, and any SKILL.md ambiguity encountered (quote the line).
Fixes go in the pack as a follow-up commit — never edit expected results
to match output.
