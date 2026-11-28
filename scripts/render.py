#!/usr/bin/env python3
"""
render.py · deterministic HTML film → MP4 chunks → one video (+ audio).

The page must define window.renderAtAsync(t) (draw the frame for time t, await image decodes).
  python3 render.py film.html DUR [--fps=30] [--step=4] [--out=out] [--jobs=2] [--only=x03,x07]
  python3 render.py film.html DUR --mux=mix.wav --name=final.mp4      # after all chunks exist
Chunks are xNN.mp4 of STEP seconds; each is written to xNN.tmp.mp4 and renamed only when ffmpeg exits 0,
so a stopped render never leaves a short file that looks finished. Re-render only the chunks a change touches.
"""
import asyncio, os, subprocess, sys
args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
if len(args) < 2: sys.exit(__doc__)
HTML, DUR = os.path.abspath(args[0]), float(args[1])
FPS, STEP = int(opt.get("fps", 30)), float(opt.get("step", 4))
OUT = os.path.abspath(opt.get("out", "out")); os.makedirs(OUT, exist_ok=True)
N = int(-(-DUR // STEP))
CHUNKS = [(f"x{i + 1:02d}", round(i * STEP * FPS), round(min(DUR, (i + 1) * STEP) * FPS)) for i in range(N)]


async def worker(names):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox", "--force-color-profile=srgb", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1920, "height": 1080}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file://" + HTML); await pg.wait_for_load_state("networkidle"); await pg.evaluate("document.fonts.ready")
        for name, a, e in CHUNKS:
            if name not in names: continue
            tmp = f"{OUT}/{name}.tmp.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            for i in range(a, e):
                await pg.evaluate(f"renderAtAsync({i / FPS})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() == 0: os.replace(tmp, f"{OUT}/{name}.mp4"); print(name, e - a, "frames ok", flush=True)
            else: print(name, "FAILED", flush=True)
        if errs: print("page errors:", errs[:5])
        await b.close()


def mux():
    lst = f"{OUT}/list.txt"
    open(lst, "w").write("".join(f"file '{OUT}/{n}.mp4'\n" for n, _, _ in CHUNKS))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{OUT}/video_only.mp4"], check=True)
    name = opt.get("name", "final.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/video_only.mp4", "-i", opt["mux"], "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    f"{OUT}/{name}"], check=True)
    prev = name.replace(".mp4", "-preview720.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/{name}", "-vf", "scale=1280:720", "-c:v", "libx264", "-crf", "24",
                    "-preset", "veryfast", "-c:a", "copy", f"{OUT}/{prev}"], check=True)
    print("wrote", name, "and", prev)


if "mux" in opt: mux(); sys.exit()
want = opt["only"].split(",") if "only" in opt else [c[0] for c in CHUNKS]
jobs = max(1, int(opt.get("jobs", 2)))
groups = [want[i::jobs] for i in range(jobs)]
if len(sys.argv) > 1 and opt.get("_child"):
    asyncio.run(worker(opt["_child"].split(",")))
else:
    procs = [subprocess.Popen([sys.executable, __file__] + sys.argv[1:] + [f"--_child={','.join(g)}"]) for g in groups if g]
    sys.exit(max(p.wait() for p in procs))
