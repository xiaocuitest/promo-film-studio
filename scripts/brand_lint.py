#!/usr/bin/env python3
"""
brand_lint.py · catch off-brand colours, weights and radii in a film before rendering.
  python3 brand_lint.py brandkit.json film.html [mascot.js …]
Reports every hex/rgb colour that is not in the kit (allowing alpha variants of kit colours and pure
black/white), every font-weight above the kit's maximum, and border-radius values outside the kit's
radius scale × the video scale factor. Exit code 1 if anything is off, so it can gate a render.
The kit may whitelist extra colours under "allow" (e.g. mascot gradient stops, footage-matched shadows).
"""
import json, re, sys

kit = json.load(open(sys.argv[1], encoding="utf-8"))
files = sys.argv[2:]


def norm(c):
    c = c.lower()
    if c.startswith("#"):
        h = c[1:]
        if len(h) in (3, 4): h = "".join(x * 2 for x in h[:3])
        return "#" + h[:6]
    m = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", c)
    return "#%02x%02x%02x" % tuple(int(x) for x in m.groups()) if m else c


palette = {norm(v) for v in kit["colors"].values()} | {norm(v) for v in kit.get("allow", [])} | {"#ffffff", "#000000"}
max_w = int(kit.get("type", {}).get("max_weight", 700))
scale = float(kit.get("video_scale", 1.7))
radii = sorted({round(float(r) * scale) for r in kit.get("radius", {}).values() if str(r).replace(".", "").isdigit()})
bad = 0
for f in files:
    s = open(f, encoding="utf-8").read()
    for i, line in enumerate(s.split("\n"), 1):
        scan = re.sub(r"var\(--[\w-]+\s*,[^)]*\)", "", line)   # fallbacks inside var(--x, #fff) are not used when brand.css loads
        for m in re.finditer(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([^)]*\)", scan):
            if norm(m.group(0)) not in palette:
                bad += 1; print(f"{f}:{i}: colour {m.group(0)} not in kit")
        for m in re.finditer(r"font-weight[:=]\s*\"?(\d{3})", line):
            if int(m.group(1)) > max_w:
                bad += 1; print(f"{f}:{i}: font-weight {m.group(1)} > {max_w}")
        if radii:
            for m in re.finditer(r"border-radius:\s*(\d+)px", line):
                r = int(m.group(1))
                if r < 40 and min(abs(r - x) for x in radii) > 4:
                    print(f"{f}:{i}: radius {r}px is off the kit scale ×{scale} {radii} (warning)")
print(f"{bad} brand issue(s)" if bad else "brand lint clean")
sys.exit(1 if bad else 0)
