# Auto-shorts test fixture

Synthetic 90s test video (testsrc2 + tone bursts at 10-22s, 42-58s, 70-80s) used to verify detection/render locally; not committed (regenerable):

```bash
ffmpeg -f lavfi -i testsrc2=size=1280x720:rate=30:duration=90 -i tone.wav -shortest ...
python3 ../scripts/autocut.py long-test.mp4 --top 2 --crop blur
# verified: window starting 10s ranked first (peak -7.7dB), output 1080x1920
```
