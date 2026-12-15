# Auto-shorts test fixture

Synthetic 90s test video (testsrc2 + tone bursts at 10-22s, 42-58s, 70-80s) used to verify detection/render locally; not committed (regenerable):

```bash
ffmpeg -f lavfi -i testsrc2=size=1280x720:rate=30:duration=90 -i tone.wav -shortest ...
python3 ../scripts/autocut.py long-test.mp4 --top 2 --crop blur
# verified: window starting 10s ranked first (peak -7.7dB), output 1080x1920
```

## ChatGPT-test (2026-12-15) + fixes doorgevoerd
ChatGPT gradeerde stories-reels PASS (met 1 afwijking: "founder in camera"
i.p.v. voiceover/screen — brandregel is voiceover-only) en auto-shorts
planning PASS. Zijn code-review vond 5 echte gebreken; gefixt en opnieuw
getest: (1) --brand-json wordt gelezen (accent/font in ASS-captions),
(2) SRT-cues per clip verschoven naar clip-lokale ASS-tijden,
(3) vensters 25/35/45/55s + end-snap op stiltegrens, (4) --crop none,
(5) loudnorm nagemeten in manifest (-14.0 LUFS geverifieerd op testclip).
