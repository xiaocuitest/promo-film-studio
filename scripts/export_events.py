#!/usr/bin/env python3
"""
export_events.py · dump a film page's window.__EVENTS (keys, clicks, messages, notifications…) to JSON.
  python3 export_events.py film.html [--out=events.json] [--vo=cues.json]
If the page also fills window.__VO ([{file,t,pan?}]), --vo writes those voice cues for mix.py.
The film page pushes {t, k} entries while it builds its timeline (see templates/screenlife_template.html);
scripts/sfx_events.py turns them into a sound-effects stem that lands on the exact frame.
"""
import asyncio, json, os, sys
from collections import Counter

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
if not args: sys.exit(__doc__)


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file://" + os.path.abspath(args[0])); await pg.wait_for_timeout(400)
        ev = await pg.evaluate("window.__EVENTS || []")
        vo = await pg.evaluate("window.__VO || []")
        await b.close()
    if errs: print("page errors:", errs)
    ev = sorted(ev, key=lambda e: e["t"])
    out = opt.get("out", "events.json")
    json.dump(ev, open(out, "w"), ensure_ascii=False)
    print(f"wrote {out}: {len(ev)} events", dict(Counter(e['k'] for e in ev)))
    if opt.get('vo'):
        json.dump(sorted(vo, key=lambda c: c['t']), open(opt['vo'], 'w'), ensure_ascii=False); print(f"wrote {opt['vo']}: {len(vo)} voice cues")

asyncio.run(main())
