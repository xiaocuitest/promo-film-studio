#!/usr/bin/env python3
"""
extract_frames.py · AI shot → 1920×1080 frame sequence (24 fps) + a timed contact sheet to read the action.
  python3 extract_frames.py shots/N4_final_1.mp4 frames/N4 [--fps=24] [--every=0.25]
Writes frames/N4/0001.jpg … and frames/N4/_sheet.jpg (one thumbnail every 0.25 s with its time stamp).
Read the sheet before timing anything: note when each action starts/ends (e.g. "1.25–2.5 stretches,
3.5–4.75 walks away waving") and where the free space is for overlays and the mascot.
480p drafts can be used the same way for layout; swap in the 1080p final later without retiming.
"""
import glob, os, subprocess, sys
from PIL import Image, ImageDraw
args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
src, out = args[0], args[1]; fps = int(opt.get("fps", 24)); every = float(opt.get("every", .25))
os.makedirs(out, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf",
                f"fps={fps},scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080", "-q:v", "2", f"{out}/%04d.jpg"], check=True)
fr = sorted(glob.glob(f"{out}/[0-9]*.jpg")); step = max(1, round(every * fps)); pick = fr[::step]
W, H, C = 384, 216, 10
sheet = Image.new("RGB", (W * C, H * ((len(pick) + C - 1) // C)))
for i, f in enumerate(pick):
    im = Image.open(f).resize((W, H)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 64, 22], fill=(0, 0, 0)); d.text((4, 4), f"{i * step / fps:.2f}s", fill=(255, 230, 0))
    sheet.paste(im, ((i % C) * W, (i // C) * H))
sheet.save(f"{out}/_sheet.jpg", quality=82)
print(f"{len(fr)} frames ({len(fr) / fps:.2f}s) → {out}; contact sheet {out}/_sheet.jpg")
