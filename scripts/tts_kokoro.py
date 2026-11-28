#!/usr/bin/env python3
"""
tts_kokoro.py · free offline multilingual voice lines with Kokoro (kokoro-onnx).

  pip install kokoro-onnx soundfile "misaki[ja]"      # misaki only needed for Japanese
  # model files (GitHub releases of thewh1teagle/kokoro-onnx): kokoro-v1.0.onnx, voices-v1.0.bin
  python3 tts_kokoro.py lines.json out_dir [--models=DIR] [--only=id1,id2] [--audition]

lines.json: [{"id":"her1","voice":"af_heart","lang":"en-us","text":"…","speed":1.0}, …]
  lang: en-us en-gb fr-fr es pt-br it hi ja zh   (ja goes through misaki phonemes; espeak's Japanese is unusable)
  Voices that worked: EN lead af_heart · EN friend af_bella · JA male jm_kumo · FR ff_siwis · PT-BR pf_dora · ES ef_dora
--audition writes all lines into one file with gaps (out_dir/_all.wav) to send the user for a listen.
Prints each line's duration: use it to place lines on the timeline; change "speed" (0.9–1.15) to fit a beat.
"""
import json, os, sys
import numpy as np, soundfile as sf

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
if len(args) < 2: sys.exit(__doc__)
lines = json.load(open(args[0], encoding="utf-8")); out = args[1]; os.makedirs(out, exist_ok=True)
only = set(opt["only"].split(",")) if "only" in opt else None
md = opt.get("models", ".")
from kokoro_onnx import Kokoro
k = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
_ja = None
allp, sr = [], 24000
for L in lines:
    if only and L["id"] not in only: continue
    text, lang = L["text"], L.get("lang", "en-us")
    if lang.startswith("ja"):
        if _ja is None:
            from misaki import ja
            _ja = ja.JAG2P()
        r = _ja(text); ps = r[0] if isinstance(r, tuple) else r
        a, sr = k.create(ps, voice=L["voice"], speed=L.get("speed", 1.0), lang="ja", is_phonemes=True)
    else:
        a, sr = k.create(text, voice=L["voice"], speed=L.get("speed", 1.0), lang=lang)
    sf.write(os.path.join(out, L["id"] + ".wav"), a, sr)
    allp += [a, np.zeros(int(sr * .6))]
    print(f'{L["id"]:<10} {lang:<6} {len(a) / sr:5.2f}s  {text[:60]}')
if "audition" in opt and allp:
    x = np.concatenate(allp); sf.write(os.path.join(out, "_all.wav"), x / max(1e-9, np.abs(x).max()) * .9, sr)
