# ffmpeg recipes (video-studio route B: template montage)

All assume 1080×1350 brand posters (4:5) → 1080×1920 (9:16) output.

## Poster → vertical video with slow zoom (Ken Burns)
```bash
ffmpeg -loop 1 -i poster.png -f lavfi -i anullsrc=r=44100:cl=stereo \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='min(zoom+0.0015,1.5)':d=150:s=1080x1920:fps=30" \
  -t 5 -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -shortest out.mp4
```

## Voiceover + quiet music bed (ducked)
```bash
ffmpeg -i video.mp4 -i voice.wav -i music.mp3 -filter_complex \
  "[2:a]volume=0.25[mus];[1:a][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[out]" \
  -map 0:v -map "[out]" -c:v copy -c:a aac -b:a 160k final.mp4
```

## Burn captions (ASS/SRT, brand font)
```bash
ffmpeg -i final.mp4 -vf "subtitles=captions.ass:fontsdir=/usr/share/fonts" \
  -c:v libx264 -crf 19 -c:a copy captioned.mp4
```
Keep caption block above y≈1500 (1920 canvas) and clear of the right rail.

## Crossfade two posters (1 s dissolve)
```bash
ffmpeg -loop 1 -t 4 -i a.png -loop 1 -t 4 -i b.png -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30[a];\
   [1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30[b];\
   [a][b]xfade=transition=fade:duration=1:offset=3[v]" -map "[v]" -c:v libx264 -pix_fmt yuv420p out.mp4
```

## QC probes
```bash
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate,codec_name -of default=noprint_wrappers=1 final.mp4
ffmpeg -i final.mp4 -af loudnorm=I=-14:TP=-1.5:print_format=summary -f null - 2>&1 | tail -12
```
