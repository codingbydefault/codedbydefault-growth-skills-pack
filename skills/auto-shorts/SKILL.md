---
name: auto-shorts
description: Auto-cut long videos into vertical Shorts/Reels/TikToks — hook detection (loudness peaks, silence gaps, optional transcript scoring), smart 9:16 cropping (center or blurred-fill), burned captions, and loudness normalization. Use when asked to turn a webinar, podcast, stream, or long recording into shorts/clips.
metadata:
  version: "1.0.0"
  origin: CodedByDefault original
  license: MIT
---

# Auto-Shorts (long video → vertical clips)

Turn one long recording into 3–10 publishable vertical clips. Detection is
automatic; **selection stays human** — the script proposes, you approve
(`video-studio` QA + `short-video-distribution` publishing apply after).

## Pipeline

1. **Probe** — duration/resolution/fps via ffprobe.
2. **Detect hooks** — per-second energy (ffmpeg `astats`) + silence gaps
   (`silencedetect`): windows that start right after a pause, peak loud,
   and run 25–55 s. Optional: score windows by transcript keywords
   (`--srt file.srt`, words like *mistake, stop, secret, free, never* +).
3. **Cut** — extract window with ≤0.5 s pad, hard-cut on silence boundaries.
4. **Crop 9:16** — `--crop center` (16:9 source, watches center action) or
   `--crop blur` (blurred stretched background + full frame on top; safest
   for screen recordings/text — nothing important gets cut off).
5. **Captions** — burn from SRT (`--srt`) in brand font if provided; else
   mark clip `NEEDS-CAPTIONS` in the manifest (assistant/human transcribes).
6. **Normalize** — loudnorm −14 LUFS, true-peak −1.5, H.264 CRF 19, AAC 160k.
7. **Manifest** — JSON per clip: window, score reasons, hook line guess
   (first transcript sentence if SRT), crop mode, QA flags.

## Usage

```bash
# detect only (prints ranked windows)
python3 scripts/autocut.py video.mp4 --detect-only

# render top 3 clips, blurred-fill crop, with captions from SRT
python3 scripts/autocut.py video.mp4 --top 3 --crop blur \
  --srt transcript.srt --brand-json ../../brand-reference/codedbydefault/brand.json \
  --out ./clips/
```

Requirements: ffmpeg/ffprobe. Optional: an `.srt` transcript (Whisper,
YouTube subs via yt-dlp `--write-subs`, or editor export). No transcript =
audio-energy detection only (weaker ranking, still cut-accurate).

## Ranking logic (transparent, tunable)

Score = loudness-peak percentile + keyword hits (SRT) + pause-before-start
bonus − penalty for starting mid-word (silence-boundary snap fixes this) −
penalty >55 s. Windows snap to silence boundaries so cuts don't chop words.

## Crop guidance

| Source | Mode | Why |
|---|---|---|
| Talking head centered | `center` | face/subject survives 9:16 |
| Screen recording / slides / text | `blur` | never lose UI text |
| Wide stage/multiple people | `blur` or manual | center crop loses people — flag in manifest |
| Already 9:16 | `none` | passthrough |

Face-tracking crop needs OpenCV (not default); if installed later, add
`--crop face` mode. Until then: `blur` is the safe professional default.

## QA checklist (skill)
- [ ] Clip starts ≤0.5 s after a pause, no chopped first word (listen first 2 s)
- [ ] 1080×1920 (or source-height scaled), captions in safe zone (not under UI)
- [ ] −14 LUFS measured, no clipping; hook line readable in manifest
- [ ] Manifest reviewed by human; rejected clips deleted, not posted "to fill"
- [ ] PII/secrets in screen content blurred before export

## Guardrails
Consented footage only; music licensed. Auto-cut ≠ auto-post: clip approval
and publishing stay separate steps (`short-video-distribution`).
