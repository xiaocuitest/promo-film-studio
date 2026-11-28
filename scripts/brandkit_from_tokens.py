#!/usr/bin/env python3
"""
brandkit_from_tokens.py · turn a product's design tokens into the film's brand kit.
  python3 brandkit_from_tokens.py <tokens.json | styles.css> [more …] --out=brandkit.json --css=brand.css [--scale=1.7]

Accepts: a token list like [{"name","type","value"}] (or {"tokens":[…]}), a flat {"name": "value"} map,
W3C-style {"group":{"name":{"$value":…}}} trees, and CSS files (custom properties --x: value, plus the most
used hex colours when there are no variables). Writes:
  brandkit.json   colors{}, gradients{}, type{family, max_weight, sizes}, radius{}, shadow{}, video_scale, roles{}
  brand.css       :root{--c-<name>…; --brand; --brand-soft; --pending; --text-1/2/3; --line; --ok; --warn; --danger;
                  --grad; --wash; --r-card; --shadow-card; --font} sized for 1080p video
roles{} is a best guess (by token name) of brand/soft/pending/text/line/state colours: check it, fix it by hand.
video_scale: product UIs are designed for ~1440 px desktops at 14 px body text; on a 1920×1080 film the
same card reads right at ~1.6–1.8×, so px values in brand.css are multiplied by it.
"""
import json, re, sys, collections

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
S = float(opt.get("scale", 1.7))
tok = {}


def walk(o, pre=""):
    if isinstance(o, dict):
        if "$value" in o or "value" in o and not isinstance(o.get("value"), (dict, list)):
            tok[pre.strip("-")] = str(o.get("$value", o.get("value"))); return
        for k, v in o.items(): walk(v, f"{pre}-{k}")
    elif isinstance(o, list):
        for it in o:
            if isinstance(it, dict) and "name" in it and "value" in it: tok[it["name"]] = str(it["value"])
    elif isinstance(o, (str, int, float)): tok[pre.strip("-")] = str(o)


for f in args:
    txt = open(f, encoding="utf-8").read()
    if f.endswith(".json"):
        d = json.loads(txt); walk(d.get("tokens", d) if isinstance(d, dict) else d)
        if isinstance(d, dict) and "productTokens" in d: walk(d["productTokens"])
    else:
        found = dict(re.findall(r"--([\w-]+)\s*:\s*([^;]+);", txt))
        tok.update({k: v.strip() for k, v in found.items()})
        if not found:
            for i, (c, n) in enumerate(collections.Counter(h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", txt)).most_common(16)):
                tok[f"css-common-{i + 1}"] = c

is_color = lambda v: bool(re.match(r"^(#[0-9a-fA-F]{3,8}|rgba?\()", v.strip()))
colors = {k: v for k, v in tok.items() if is_color(v)}
grads = {k: v for k, v in tok.items() if "gradient" in v}
px = lambda v: float(re.match(r"([\d.]+)", v).group(1)) if re.match(r"[\d.]+px", v) else None
radius = {k: px(v) for k, v in tok.items() if "radius" in k and px(v) is not None and px(v) < 100}
sizes = {k: px(v) for k, v in tok.items() if re.search(r"(type|font).*size", k) and px(v)}
weights = [int(v) for k, v in tok.items() if "weight" in k and v.strip().isdigit()]
family = next((v for k, v in tok.items() if re.search(r"(type|font)-family$", k)), "Inter, sans-serif")
shadow = {k: v for k, v in tok.items() if "shadow" in k and "rgba" in v}


def pick(*pats, default=None):
    for p in pats:
        for k, v in colors.items():
            if re.search(p, k): return v
    return default


roles = {
    "brand": pick(r"brand-primary$", r"primary$", r"accent", r"brand"),
    "brand_soft": pick(r"brand-soft", r"primary-soft", r"brand-.*tint"),
    "pending": pick(r"pending", r"brand-soft"),
    "text1": pick(r"text-primary$", r"text-default", default="#111827"),
    "text2": pick(r"text-secondary$", default="#4b5563"),
    "text3": pick(r"text-tertiary$", r"text-muted", default="#9ca3af"),
    "line": pick(r"border-default$", r"border$", default="#e5e7eb"),
    "muted": pick(r"surface-muted", r"fill-subtle", default="#f3f4f6"),
    "ok": pick(r"success", default="#16a34a"), "warn": pick(r"warning", default="#d97706"), "danger": pick(r"danger|error", default="#dc2626"),
    "grad_start": pick(r"gradient-start"), "grad_end": pick(r"gradient-end"),
}
kit = {"colors": colors, "gradients": grads, "roles": roles,
       "type": {"family": family, "max_weight": max(weights) if weights else 700, "sizes": sizes},
       "radius": radius, "shadow": shadow, "video_scale": S, "allow": []}
json.dump(kit, open(opt.get("out", "brandkit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = roles; R = lambda k, d: f"{round((radius.get(k) or d) * S)}px"
css = [":root{"]
css += [f"  --c-{re.sub(r'[^a-z0-9-]', '-', k.lower())}: {v};" for k, v in colors.items()]
css += [f"  --brand: {r['brand']};", f"  --brand-soft: {r['brand_soft'] or r['brand'] + '1f'};", f"  --pending: {r['pending'] or r['brand_soft']};",
        f"  --text-1: {r['text1']};", f"  --text-2: {r['text2']};", f"  --text-3: {r['text3']};", f"  --line: {r['line']};", f"  --muted: {r['muted']};",
        f"  --ok: {r['ok']};", f"  --warn: {r['warn']};", f"  --danger: {r['danger']};",
        f"  --grad: linear-gradient(90deg, {r['brand']} 0%, {r['grad_start'] or r['brand']} 67%, {r['grad_end'] or r['brand']} 96%);",
        f"  --wash: linear-gradient(125deg, #FFFFFF 0%, {r['brand_soft'] or '#F3F4F6'} 100%); /* replace with the product's own hero wash */",
        f"  --r-card: {R('radius-lg', 12)}; --r-chip: {R('radius-md', 8)}; --r-pill: 999px;",
        "  --shadow-card: 0 18px 60px rgba(17,24,39,.20), 0 2px 8px rgba(17,24,39,.06);",
        f"  --font: {family}; --w-max: {kit['type']['max_weight']};", "}"]
open(opt.get("css", "brand.css"), "w", encoding="utf-8").write("\n".join(css) + "\n")
print(f"{len(colors)} colours, {len(radius)} radii, max weight {kit['type']['max_weight']}, family {family[:40]}")
print("roles:", json.dumps(roles, ensure_ascii=False))
