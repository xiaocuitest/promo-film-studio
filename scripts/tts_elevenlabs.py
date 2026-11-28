#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ElevenLabs voice-over (paid; the most natural English). Python3 + curl only.
Lines come from 配音稿.json; outputs go to 配音/. Rename to suit the project. Free offline option: tts_kokoro.py.
只用 macOS 自带工具（python3 + curl），不需要安装任何东西。
API Key 放在同目录的 elevenlabs_config.json 里，不会打印，也不会出现在命令行参数里。

用法（在"终端"里，先 cd 到这个文件夹）：
  python3 tts_elevenlabs.py 试音                用同一句台词给几个候选女声各生成一段，挑一个最自然的
  python3 tts_elevenlabs.py 音色                列出你账号里能用的所有音色（名字、口音、ID）
  python3 tts_elevenlabs.py 配音 <音色名或ID>    按 配音稿.json 逐句生成正式配音，存进 配音/ 文件夹
"""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, "elevenlabs_config.json")
SCRIPT_PATH = os.path.join(HERE, "配音稿.json")
LOG_PATH = os.path.join(HERE, "配音记录.json")
API = "https://api.elevenlabs.io/v1"

# 候选音色：ElevenLabs 预置的美式/英式女声（账号里没有的会自动跳过）
CANDIDATES = [
    ("Sarah", "EXAVITQu4vr4xnSDxMaL"),
    ("Jessica", "cgSgspJ2msm6clMCkdW9"),
    ("Laura", "FGY2WhTYpPnrIDTdsKH5"),
    ("Matilda", "XrExE9yKIg1WjnnlVkGX"),
    ("Rachel", "21m00Tcm4TlvDq8ikWAM"),
    ("Alice-英音", "Xb7hH8MSUJpSbSDYk0k2"),
]
AUDITION_TEXT = os.environ.get("AUDITION_TEXT", "Some days you finish everything you planned. Today was one of those days.")
MODEL_FALLBACK = ["eleven_v4", "eleven_v3", "eleven_multilingual_v2"]


def say(m):
    print(m, flush=True)


def load_cfg():
    if not os.path.exists(CFG_PATH):
        sys.exit("找不到 elevenlabs_config.json。")
    c = json.load(open(CFG_PATH, encoding="utf-8"))
    if not c.get("api_key"):
        sys.exit("elevenlabs_config.json 里还没填 api_key。用文本编辑打开它，把 Key 粘在引号里，保存后再运行。")
    return c


def call(cfg, method, path, body=None, out=None):
    """调用 ElevenLabs。Key 通过 stdin 交给 curl，不进命令行参数。返回 (http状态码, 文本或None)。"""
    url = API + path
    lines = [f'url = "{url}"', f'request = "{method}"', "silent", "show-error", "max-time = 180",
             f'header = "xi-api-key: {cfg["api_key"]}"', 'write-out = "%{http_code}"']
    tmp = None
    if body is not None:
        fd, tmp = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False)
        lines += ['header = "Content-Type: application/json"', f'data-binary = "@{tmp}"']
    resp = out or tempfile.mkstemp(suffix=".resp")[1]
    lines.append(f'output = "{resp}"')
    try:
        r = subprocess.run(["curl", "-K", "-"], input="\n".join(lines), capture_output=True, text=True)
    finally:
        if tmp:
            os.remove(tmp)
    if r.returncode != 0:
        raise RuntimeError(f"网络请求失败：{r.stderr.strip()}")
    code = int(r.stdout.strip() or 0)
    text = None
    if code >= 300 or out is None:
        with open(resp, "rb") as f:
            text = f.read().decode("utf-8", "replace")
        if out and os.path.exists(out):
            os.remove(out)
    if out is None:
        os.remove(resp)
    return code, text


def tts(cfg, voice_id, text, out_path):
    """生成一句。按 eleven_v4 → v3 → multilingual_v2 依次尝试，模型不可用才换下一个。"""
    if cfg.get("_ok_model"):
        models = [cfg["_ok_model"]]
    else:
        models = [cfg.get("model_id")] if cfg.get("model_id") else []
    models += [m for m in MODEL_FALLBACK if m not in models]
    vs = {"stability": cfg.get("stability", 0.45), "similarity_boost": cfg.get("similarity_boost", 0.8),
          "style": cfg.get("style", 0.3), "use_speaker_boost": True, "speed": cfg.get("speed", 1.0)}
    last = ""
    for m in models:
        body = {"text": text, "model_id": m, "voice_settings": vs}
        code, err = call(cfg, "POST", f"/text-to-speech/{voice_id}?output_format=mp3_44100_192", body, out_path)
        if code < 300:
            cfg["_ok_model"] = m
            return m
        last = f"{code} {(err or '')[:300]}"
        if code == 401:
            raise RuntimeError("Key 不对或已失效（401）。请检查 elevenlabs_config.json。")
        if code == 404 and "voice" in (err or "").lower():
            raise LookupError(last)
        if "model" not in (err or "").lower():
            raise RuntimeError(f"接口返回 {last}")
        say(f"  模型 {m} 不可用，换下一个……")
    raise RuntimeError(f"所有模型都不可用：{last}")


def log_add(item):
    log = json.load(open(LOG_PATH, encoding="utf-8")) if os.path.exists(LOG_PATH) else {"chars": 0, "items": []}
    log["chars"] += item.get("chars", 0)
    log["items"].append(item)
    json.dump(log, open(LOG_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def cmd_voices(cfg):
    code, text = call(cfg, "GET", "/voices")
    if code >= 300:
        raise RuntimeError(f"接口返回 {code} {text[:300]}")
    for v in json.loads(text).get("voices", []):
        lb = v.get("labels") or {}
        say(f"{v.get('name','?'):<22} {v['voice_id']}  {lb.get('gender','')} {lb.get('accent','')} {lb.get('age','')} {lb.get('use_case') or lb.get('descriptive','')}")


def cmd_audition(cfg):
    d = os.path.join(HERE, "试音"); os.makedirs(d, exist_ok=True)
    for name, vid in CANDIDATES:
        out = os.path.join(d, f"{name}.mp3")
        try:
            m = tts(cfg, vid, AUDITION_TEXT, out)
            say(f"  ✓ {name}（{m}）→ 试音/{name}.mp3")
            log_add({"type": "试音", "voice": name, "voice_id": vid, "model": m, "chars": len(AUDITION_TEXT), "time": time.strftime("%H:%M:%S")})
        except LookupError:
            say(f"  - {name} 不在你的账号里，跳过")
    say("完成。在访达里打开 试音 文件夹逐个听，告诉 Claude 你选哪个。")


def resolve_voice(cfg, arg):
    for name, vid in CANDIDATES:
        if arg.lower() in (name.lower(), vid.lower()):
            return name, vid
    return arg, arg  # 当作音色 ID


def cmd_dub(cfg, arg):
    name, vid = resolve_voice(cfg, arg)
    lines = json.load(open(SCRIPT_PATH, encoding="utf-8"))
    d = os.path.join(HERE, "配音"); os.makedirs(d, exist_ok=True)
    total = 0
    for ln in lines:
        text = ln["text"].strip()
        if not text or text.startswith("TODO"):
            say(f"  - {ln['id']} 还没定稿，跳过"); continue
        out = os.path.join(d, f"{ln['id']}.mp3")
        m = tts(cfg, vid, text, out)
        total += len(text)
        say(f"  ✓ {ln['id']}  {text}")
        log_add({"type": "配音", "id": ln["id"], "voice": name, "voice_id": vid, "model": m, "chars": len(text), "time": time.strftime("%H:%M:%S")})
    say(f"完成，共 {total} 个字符。告诉 Claude 来合成。")


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cfg = load_cfg()
    try:
        cmd = sys.argv[1]
        if cmd in ("试音", "audition"): cmd_audition(cfg)
        elif cmd in ("音色", "voices"): cmd_voices(cfg)
        elif cmd in ("配音", "dub") and len(sys.argv) > 2: cmd_dub(cfg, sys.argv[2])
        else: print(__doc__)
    except (RuntimeError, LookupError) as e:
        sys.exit(f"出错了：{e}\n把这段话发给 Claude 就行（里面不含你的 API Key）。")


if __name__ == "__main__":
    main()
