#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ark_gen.py · character sheets and shots on Volcengine Ark (Seedream images, Seedance video).
Needs only python3 + curl (+ sips on macOS for shrinking big reference images).

The API key lives in ark_config.json next to the project. It is never printed, logged or put in argv:
curl reads it from a config passed on stdin.

  python3 ark_gen.py check                     validate project.json (unique keys, refs exist)
  python3 ark_gen.py cast [Name ...]           one character sheet per cast member (all if no names)
  python3 ark_gen.py shot <SHOT> [n]           n versions of a shot (480p drafts if draft_first)
  python3 ark_gen.py final <SHOT_draft_k> ...  upgrade chosen drafts to the final resolution
  python3 ark_gen.py status                    credits used and files
  add --dry-run to print the request body (references elided) without calling the API

Files (all relative to --dir, default: current folder):
  ark_config.json   {base_url, ark_api_key, image_model, video_model, max_images, max_videos,
                     watermark, draft_first, resolution}
  project.json      {style, tail, cast:{Name:{label, sheet}}, shots:{KEY:{refs:[Name..], prompt}}}
  cast/<Name>.png   the chosen sheet for each cast member (copy the one the user picks here)
  cast_sheets/      generated sheets      shots/   generated videos      gen_log.json   credit log
"""
import base64, json, os, shutil, subprocess, sys, tempfile, time

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY = "--dry-run" in sys.argv
HERE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--dir=")), os.getcwd())
P = lambda *x: os.path.join(HERE, *x)


def say(m): print(m, flush=True)


def _no_dupes(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise SystemExit(f"project.json has the key '{k}' twice — the second silently replaces the first. Rename one.")
        d[k] = v
    return d


def load_project():
    if not os.path.exists(P("project.json")):
        sys.exit("project.json not found (see templates/project.example.json).")
    return json.load(open(P("project.json"), encoding="utf-8"), object_pairs_hook=_no_dupes)


def load_cfg():
    if not os.path.exists(P("ark_config.json")):
        sys.exit("ark_config.json not found (copy templates/ark_config.example.json and paste the key into it yourself).")
    c = json.load(open(P("ark_config.json"), encoding="utf-8"))
    if not c.get("ark_api_key") and not DRY:
        sys.exit("ark_config.json has no ark_api_key yet.")
    return c


def load_log():
    if os.path.exists(P("gen_log.json")):
        return json.load(open(P("gen_log.json"), encoding="utf-8"))
    return {"images_used": 0, "videos_used": 0, "items": []}


def save_log(log): json.dump(log, open(P("gen_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def curl_json(cfg, method, path, body=None):
    if DRY:
        def elide(o):
            if isinstance(o, dict): return {k: elide(v) for k, v in o.items()}
            if isinstance(o, list): return [elide(v) for v in o]
            if isinstance(o, str) and o.startswith("data:image"): return o[:30] + "…(base64 elided)"
            return o
        say(f"[dry-run] {method} {path}\n" + json.dumps(elide(body), ensure_ascii=False, indent=1))
        return {"id": "dry-run", "status": "succeeded", "data": [{"url": ""}], "content": {"video_url": ""}}
    url = cfg["base_url"].rstrip("/") + path
    lines = [f'url = "{url}"', f'request = "{method}"', "silent", "show-error",
             'header = "Content-Type: application/json"',
             f'header = "Authorization: Bearer {cfg["ark_api_key"]}"',
             'write-out = "\\n%{http_code}"', "max-time = 120"]
    tmp = None
    if body is not None:
        fd, tmp = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f: json.dump(body, f, ensure_ascii=False)
        lines.append(f'data-binary = "@{tmp}"')
    try:
        r = subprocess.run(["curl", "-K", "-"], input="\n".join(lines), capture_output=True, text=True)
    finally:
        if tmp: os.remove(tmp)
    if r.returncode != 0: raise RuntimeError(f"network error: {r.stderr.strip()}")
    text, _, code = r.stdout.rpartition("\n")
    try: data = json.loads(text) if text.strip() else {}
    except json.JSONDecodeError: data = {"raw": text[:500]}
    if not code.startswith("2"):
        raise RuntimeError(f"API {code}: {json.dumps(data.get('error', data), ensure_ascii=False)[:600]}")
    return data


def download(url, out):
    if DRY: return
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "600", "-o", out, url], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) == 0:
        raise RuntimeError(f"download failed: {r.stderr.strip()}")


def as_data_url(path):
    ext, src = os.path.splitext(path)[1].lower(), path
    if os.path.getsize(path) > 3_000_000:
        small = os.path.join(tempfile.gettempdir(), "ark_ref.jpg")
        if shutil.which("sips"):
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90", "-Z", "2048", path, "--out", small], capture_output=True)
        elif shutil.which("ffmpeg"):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf", "scale='min(2048,iw)':-2", "-q:v", "3", small], capture_output=True)
        if os.path.exists(small): src, ext = small, ".jpg"
    mime = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}.get(ext, "png")
    return f"data:image/{mime};base64," + base64.b64encode(open(src, "rb").read()).decode()


def find_cast(name):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        if os.path.exists(P("cast", name + ext)): return P("cast", name + ext)
    if DRY: return None
    sys.exit(f"No chosen sheet for {name}: put the one the user picked at cast/{name}.png")


def match(key, keys):
    return next((k for k in keys if k.lower() == key.lower()), key)


def credits(cfg, log, kind):
    cap = int(cfg.get("max_images" if kind == "image" else "max_videos", 0))
    used = log["images_used" if kind == "image" else "videos_used"]
    return cap - used, cap


def cmd_check(pj):
    cast, shots = pj.get("cast", {}), pj.get("shots", {})
    ok = True
    for k, s in shots.items():
        for r in s.get("refs", []):
            if r not in cast: say(f"  shot {k}: ref '{r}' is not in cast"); ok = False
            elif not find_cast(r) and not DRY: ok = False
        if len(s.get("prompt", "")) < 30: say(f"  shot {k}: prompt looks too short")
    say(f"{len(cast)} cast, {len(shots)} shots — " + ("OK" if ok else "fix the items above"))


def cmd_cast(cfg, log, pj, names):
    cast = pj["cast"]
    for name in names or list(cast):
        name = match(name, cast)
        if name not in cast: sys.exit(f"Unknown cast member {name}. Known: {', '.join(cast)}")
        left, cap = credits(cfg, log, "image")
        if left <= 0 and not DRY: sys.exit(f"Image credits used up ({cap}). Ask the user before raising max_images.")
        os.makedirs(P("cast_sheets"), exist_ok=True)
        body = {"model": cfg["image_model"], "prompt": cast[name]["sheet"], "size": "2560x1440",
                "response_format": "url", "watermark": bool(cfg.get("watermark", False))}
        try: d = curl_json(cfg, "POST", "/images/generations", body)
        except RuntimeError as e:
            if "size" not in str(e).lower(): raise
            body["size"] = "2K"; d = curl_json(cfg, "POST", "/images/generations", body)
        if DRY: continue
        log["images_used"] += 1; save_log(log)
        k = len([f for f in os.listdir(P("cast_sheets")) if f.startswith(name + "_")]) + 1
        out = P("cast_sheets", f"{name}_{k}.png"); download(d["data"][0]["url"], out)
        log["items"].append({"type": "image", "name": f"{name}_{k}", "file": os.path.relpath(out, HERE), "time": time.strftime("%F %T")}); save_log(log)
        say(f"  saved {os.path.relpath(out, HERE)}")


def poll(cfg, tid, label):
    if DRY: return {"content": {"video_url": ""}}
    t0, last = time.time(), ""
    while True:
        d = curl_json(cfg, "GET", f"/contents/generations/tasks/{tid}")
        st = d.get("status", "")
        if st != last: say(f"  {label}: {st}"); last = st
        if st == "succeeded": return d
        if st in ("failed", "expired"): raise RuntimeError(f"{label} failed: {json.dumps(d.get('error'), ensure_ascii=False)}")
        if time.time() - t0 > 40 * 60: raise RuntimeError(f"{label} still running after 40 min (task {tid}); check later with status")
        time.sleep(10)


def cmd_shot(cfg, log, pj, shot, n):
    shots, cast = pj["shots"], pj.get("cast", {})
    shot = match(shot, shots)
    if shot not in shots: sys.exit(f"Unknown shot {shot}. Known: {', '.join(shots)}")
    left, cap = credits(cfg, log, "video")
    if left <= 0 and not DRY: sys.exit(f"Video credits used up ({cap}). Ask the user before raising max_videos.")
    n = n if DRY else min(n, left)
    draft = bool(cfg.get("draft_first", True)); kind = "draft" if draft else "final"
    spec = shots[shot]; refs = spec.get("refs", [])
    ref_text = "".join(f"【图片{i + 1}】是{cast[r].get('label', r)}；" for i, r in enumerate(refs))
    keep = "保持每个人物的脸、发型和整体造型与参考图一致，画面保持统一的动画风格。" if refs else ""
    prompt = ref_text + keep + pj.get("style", "") + spec["prompt"] + pj.get("tail", "")
    urls = [as_data_url(p) if p else "data:image/png;base64,REF" for p in (find_cast(r) for r in refs)]
    os.makedirs(P("shots"), exist_ok=True)
    tasks = []
    for _ in range(n):
        body = {"model": cfg["video_model"],
                "content": [{"type": "text", "text": prompt}] + [{"type": "image_url", "image_url": {"url": u}, "role": "reference_image"} for u in urls],
                "ratio": "16:9", "duration": int(spec.get("duration", 5)), "generate_audio": False,
                "watermark": bool(cfg.get("watermark", False)),
                "resolution": "480p" if draft else cfg.get("resolution", "1080p"), "draft": draft}
        d = curl_json(cfg, "POST", "/contents/generations/tasks", body)
        if DRY: continue
        log["videos_used"] += 1
        prev = [int(it["name"].rsplit("_", 1)[1]) for it in log["items"] if it.get("name", "").startswith(f"{shot}_{kind}_") and it["name"].rsplit("_", 1)[1].isdigit()]
        name = f"{shot}_{kind}_{(max(prev) if prev else 0) + 1}"
        log["items"].append({"type": "video", "name": name, "task_id": d["id"], "draft": draft, "status": "submitted", "time": time.strftime("%F %T")}); save_log(log)
        tasks.append((name, d["id"])); say(f"  submitted {name}")
    for name, tid in tasks:
        d = poll(cfg, tid, name); out = P("shots", f"{name}.mp4"); download(d["content"]["video_url"], out)
        for it in log["items"]:
            if it.get("task_id") == tid: it["status"], it["file"] = "done", os.path.relpath(out, HERE)
        save_log(log); say(f"  saved {os.path.relpath(out, HERE)}")


def cmd_final(cfg, log, name):
    item = next((it for it in log["items"] if it.get("name") == name and it.get("draft")), None)
    if not item and not DRY: sys.exit(f"No draft called {name} (see status).")
    left, cap = credits(cfg, log, "video")
    if left <= 0 and not DRY: sys.exit(f"Video credits used up ({cap}).")
    base = {"model": cfg["video_model"], "content": [{"type": "draft_task", "draft_task": {"id": (item or {}).get("task_id", "DRAFT_TASK_ID")}}]}
    wm = {"watermark": bool(cfg.get("watermark", False))}
    # Upgrading a draft reuses its settings; extra params can be rejected with 400, so try fuller → barer bodies.
    d, last = None, None
    for body in (dict(base, resolution=cfg.get("resolution", "1080p"), **wm), dict(base, **wm), dict(base)):
        try: d = curl_json(cfg, "POST", "/contents/generations/tasks", body); break
        except RuntimeError as e:
            last = e
            if "API 400" not in str(e): raise
            say(f"  body rejected, trying a barer one: {str(e)[:200]}")
    if d is None: raise last
    if DRY: return
    log["videos_used"] += 1
    new = name.replace("_draft_", "_final_")
    log["items"].append({"type": "video", "name": new, "task_id": d["id"], "draft": False, "status": "submitted", "from": name, "time": time.strftime("%F %T")}); save_log(log)
    d = poll(cfg, d["id"], new); out = P("shots", f"{new}.mp4"); download(d["content"]["video_url"], out)
    for it in log["items"]:
        if it.get("name") == new: it["status"], it["file"] = "done", os.path.relpath(out, HERE)
    save_log(log); say(f"  saved {os.path.relpath(out, HERE)}")


def main():
    if not ARGS: print(__doc__); return
    cmd = ARGS[0]; pj = load_project()
    if cmd == "check": cmd_check(pj); return
    cfg = load_cfg(); log = load_log()
    try:
        if cmd in ("cast", "角色"): cmd_cast(cfg, log, pj, ARGS[1:])
        elif cmd in ("shot", "镜头"): cmd_shot(cfg, log, pj, ARGS[1], int(ARGS[2]) if len(ARGS) > 2 else 2)
        elif cmd in ("final", "成片"):
            for n in ARGS[1:]: cmd_final(cfg, log, n)
        elif cmd in ("status", "状态"):
            say(f"images {log['images_used']}/{cfg.get('max_images')}  videos {log['videos_used']}/{cfg.get('max_videos')}")
            for it in log["items"]: say(f"  · {it.get('name') or it['type']}  {it.get('status', '')}  {it.get('file', '')}")
        else: print(__doc__)
    except RuntimeError as e:
        save_log(log); sys.exit(f"Error: {e}\n(This message never contains the API key; it is safe to paste back to the agent.)")


if __name__ == "__main__":
    main()
