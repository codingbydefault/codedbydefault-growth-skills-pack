#!/usr/bin/env python3
"""Auto-cut long video -> vertical shorts. ffmpeg-based hook detection.

Detect: per-second RMS energy (astats) + silence boundaries (silencedetect).
Optional SRT scoring by hook keywords. Render: snap-to-silence cuts,
9:16 center/blur crop, optional burned captions, loudnorm -14 LUFS.
"""
import argparse, json, os, re, subprocess, sys

KEYWORDS = ["mistake","stop","secret","never","free","money","wrong","truth",
            "nobody","expensive","killing","fix","how to","before you"]

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def probe(path):
    r = run(["ffprobe","-v","error","-show_entries","format=duration",
             "-show_entries","stream=width,height,codec_type","-of","json",path])
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"]=="video")
    return float(d["format"]["duration"]), int(v["width"]), int(v["height"])

def energy_per_sec(path, dur):
    # RMS per audio frame, bucketed by pts_time into per-second means
    r = run(["ffmpeg","-i",path,"-af","astats=metadata=1:reset=44100,ametadata=print:key=lavfi.astats.Overall.RMS_level","-f","null","-"])
    buckets={}
    cur=None
    for line in (r.stderr or "").splitlines():
        mt=re.search(r"pts_time:([\d.]+)", line)
        if mt: cur=float(mt.group(1)); continue
        m=re.search(r"RMS_level=(-?[\d.]+|-inf)", line)
        if m and cur is not None:
            v=-60.0 if m.group(1)=="-inf" else float(m.group(1))
            buckets.setdefault(int(cur),[]).append(v)
    out=[]
    for s in range(int(dur)+1):
        vs=buckets.get(s)
        out.append(sum(vs)/len(vs) if vs else -60.0)
    return out

def silences(path):
    r = run(["ffmpeg","-i",path,"-af","silencedetect=noise=-35dB:d=0.4","-f","null","-"])
    starts=[float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", r.stderr)]
    ends=[float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
    return starts, ends

def parse_srt(path):
    if not path: return []
    txt=open(path,encoding="utf-8",errors="ignore").read()
    cues=[]
    for m in re.finditer(r"(\d+):(\d+):(\d+)[,.](\d+)\s+-->\s+(\d+):(\d+):(\d+)[,.](\d+)\n([^\n]+)", txt):
        s=int(m.group(1))*3600+int(m.group(2))*60+int(m.group(3))+int(m.group(4))/1000
        e=int(m.group(5))*3600+int(m.group(6))*60+int(m.group(7))+int(m.group(8))/1000
        cues.append((s,e,m.group(9).strip()))
    return cues

def windows(energy, ends, dur, cues):
    out=[]
    boundaries=[0.0]+sorted(ends)
    for b in boundaries:
        if b>dur-20: continue
        for length in (25,35,45,55):
            e=min(b+length, dur)
            near=[x for x in boundaries if abs(x-e)<=2.5]
            if near: e=min(near, key=lambda x: abs(x-e))
            seg=energy[int(b):int(e)] or [0]
            peak=max(seg); mean=sum(seg)/len(seg)
            kw=0; first=""
            for cs,ce,ct in cues:
                if b-1<=cs<e:
                    if not first: first=ct
                    kw+=sum(1 for k in KEYWORDS if k in ct.lower())
            score=(peak+60)*0.6+(mean+60)*0.3+kw*4
            out.append({"start":round(b,2),"end":round(e,2),"dur":round(e-b,1),
                        "peak_db":round(peak,1),"mean_db":round(mean,1),
                        "keyword_hits":kw,"score":round(score,1),
                        "first_line":first})
    out.sort(key=lambda w:-w["score"])
    picked=[]
    for w in out:
        if all(abs(w["start"]-p["start"])>40 for p in picked):
            picked.append(w)
    return picked

def ass_for_clip(cues, start, end, brand, out_path):
    """Shift SRT cues into clip-local time and write a brand-styled ASS."""
    hl = brand.get("caption_highlight", "#2DD4BF") if brand else "#2DD4BF"
    font = brand.get("font", "Noto Sans") if brand else "Noto Sans"
    def ass_time(s):
        h=int(s//3600); m=int((s%3600)//60); sec=s%60
        return f"{h}:{m:02d}:{sec:05.2f}"
    lines=["[Script Info]","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",""]
    lines.append(f"[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Brand,{font},54,&H00F4FBF9,&H00{hl[5:]}&H{hl[3:5]}{hl[1:3]},"+"&H992DD4BF,0,-1,0,0,0,0,0,0,0,0,1,3,1,2,80,80,430,1")
    for cs,ce,ct in cues:
        if ce<start or cs>end: continue
        cs2=max(cs-start,0.0); ce2=ce-start
        txt=ct.replace("\n"," ").replace(",","")
        lines.append(f"Dialogue: 0,{ass_time(cs2)},{ass_time(ce2)},Brand,,0,0,0,,{txt}")
    open(out_path,"w",encoding="utf-8").write("\n".join(lines))
    return out_path

def measure_loudnorm(path):
    r=run(["ffmpeg","-i",path,"-af","loudnorm=I=-14:TP=-1.5:print_format=summary","-f","null","-"])
    m=re.search(r"Integrated:\s*(-?[\d.]+) LUFS", r.stderr or "")
    return round(float(m.group(1)),1) if m else None

def render(src,w,out,crop,srt,brand=None,cues=None):
    vf=[]
    if crop=="none":
        vf.append("scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2")
    elif crop=="center":
        vf.append("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920")
    elif crop=="blur":
        vf.append("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];"
                  "[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
        # handled specially below
    if crop=="blur":
        fc=("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg];"
            "[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
            "fps=30")
        if srt and cues is not None:
            ass=ass_for_clip(cues, w["start"], w["end"], brand or {}, out+".ass")
            fc+=f",ass={ass}"
        cmd=["ffmpeg","-y","-v","error","-ss",str(w["start"]),"-i",src,"-t",str(w["dur"]),
             "-filter_complex",fc,"-af","loudnorm=I=-14:TP=-1.5","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",out]
    else:
        cap=""
        if srt and cues is not None:
            ass=ass_for_clip(cues, w["start"], w["end"], brand or {}, out+".ass")
            cap=f",ass={ass}"
        chain=",".join(vf+["fps=30"])+cap
        cmd=["ffmpeg","-y","-v","error","-ss",str(w["start"]),"-i",src,"-t",str(w["dur"]),
             "-vf",chain,"-af","loudnorm=I=-14:TP=-1.5","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",out]
    r=run(cmd)
    if r.returncode!=0: print("RENDER FAIL",out,r.stderr[-500:],file=sys.stderr); return False
    return True

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--detect-only",action="store_true")
    ap.add_argument("--top",type=int,default=3); ap.add_argument("--crop",default="blur",choices=["blur","center","none"])
    ap.add_argument("--srt",default=""); ap.add_argument("--brand-json",default="")
    ap.add_argument("--out",default="./clips")
    a=ap.parse_args()
    dur,W,H=probe(a.video)
    print(f"# {os.path.basename(a.video)} {dur:.0f}s {W}x{H}")
    energy=energy_per_sec(a.video,dur)
    _,ends=silences(a.video)
    cues=parse_srt(a.srt) if a.srt else []
    wins=windows(energy,ends,dur,cues)[:a.top]
    for i,w in enumerate(wins,1):
        print(f"[{i}] {w['start']:.0f}s-{w['end']:.0f}s score={w['score']} peak={w['peak_db']}dB kw={w['keyword_hits']} first={w['first_line'][:70]!r}")
    brand={}
    if a.brand_json and os.path.exists(a.brand_json):
        bj=json.load(open(a.brand_json))
        col=bj.get("colors",{})
        brand={"caption_highlight": col.get("accent","#2DD4BF"),
               "font": bj.get("fonts",{}).get("body","Noto Sans")}
    if a.detect_only: return
    os.makedirs(a.out,exist_ok=True)
    manifest=[]
    for i,w in enumerate(wins,1):
        out=os.path.join(a.out,f"clip{i:02d}_{int(w['start'])}s.mp4")
        ok=render(a.video,w,out,a.crop,a.srt,brand,cues)
        manifest.append({**w,"file":out if ok else None,"crop":a.crop,
                         "needs_captions": not bool(a.srt),
                         "loudnorm_measured": measure_loudnorm(out) if ok else None,
                         "brand_applied": bool(brand)})
        print(("OK " if ok else "FAIL ")+out)
    json.dump(manifest,open(os.path.join(a.out,"manifest.json"),"w"),indent=2)
    if not a.srt: print("NOTE: no SRT -> clips flagged NEEDS-CAPTIONS in manifest.")

if __name__=="__main__":
    main()
