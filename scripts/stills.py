#!/usr/bin/env python3
"""
stills.py · check frames before any full render.
  python3 stills.py film.html 1.0 7.3 12.3 …  [--grid] [--out=st]
Writes st/s_<t>.jpg at full size plus st/sheet.jpg (2 columns, half size) to look at in one read.
--grid draws safe-area lines (letterbox at 138px / 942px) and a 96px ruler so you can measure
landing spots for the mascot and keep overlays off faces.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright
args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
HTML, TS = os.path.abspath(args[0]), [float(x) for x in args[1:]]
OUT = opt.get("out", "st"); os.makedirs(OUT, exist_ok=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox", "--force-color-profile=srgb", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1920, "height": 1080}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file://" + HTML); await pg.wait_for_load_state("networkidle"); await pg.evaluate("document.fonts.ready")
        files = []
        for t in TS:
            await pg.evaluate(f"renderAtAsync({t})")
            f = f"{OUT}/s_{t:06.2f}.jpg"; await pg.screenshot(path=f, type="jpeg", quality=88); files.append(f)
        print("page errors:", errs or "none"); await b.close()
    from PIL import Image, ImageDraw
    W, H = 960, 540
    sheet = Image.new("RGB", (W * 2, H * ((len(files) + 1) // 2)), "black")
    for i, f in enumerate(files):
        im = Image.open(f)
        if "grid" in opt:
            d = ImageDraw.Draw(im)
            for y in (138, 942): d.line([(0, y), (1920, y)], fill=(255, 60, 60), width=2)
            for x in range(0, 1920, 96): d.line([(x, 138), (x, 150)], fill=(255, 230, 0), width=2)
            for y in range(138, 942, 96): d.line([(0, y), (12, y)], fill=(255, 230, 0), width=2)
        sheet.paste(im.resize((W, H)), ((i % 2) * W, (i // 2) * H))
    sheet.save(f"{OUT}/sheet.jpg", quality=82); print("sheet:", f"{OUT}/sheet.jpg")

asyncio.run(main())
