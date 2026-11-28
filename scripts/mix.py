#!/usr/bin/env python3
"""
mix.py · dialogue/voice-over + fx + music → one 48 kHz stereo wav, music ducked under every line.
  python3 mix.py cues.json out/mix.wav [--fx=out/fx.wav] [--music=out/music.wav] [--music-gain=2.6]
cues.json: [{"file":"vo/her1.wav","t":3.9,"pan":0}, …]   t = start second on the film clock
Ducking: music −60 % and fx −25 % while anyone speaks (350 ms smoothing). Loudness is set later by
render.py --mux (loudnorm I=-16, TP=-1.5).
"""
import json, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
SR = 48000
args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)


def rd(p):
    x, sr = sf.read(p, always_2d=True)
    return resample_poly(x, SR, sr, axis=0) if sr != SR else x


fx = rd(opt.get("fx", "out/fx.wav")); mu = rd(opt.get("music", "out/music.wav")); N = len(fx)
vo = np.zeros((N, 2)); duck = np.zeros(N)
for c in json.load(open(args[0], encoding="utf-8")):
    v = rd(c["file"]).mean(1); v = sosfilt(butter(2, 80, 'high', fs=SR, output='sos'), v); v = v / np.abs(v).max() * .9 * c.get("gain", 1)
    pan = c.get("pan", 0); l = np.cos((pan + 1) * np.pi / 4) * 1.414; r = np.sin((pan + 1) * np.pi / 4) * 1.414
    i = int(c["t"] * SR); n = min(len(v), N - i)
    if n <= 0: print("cue past the end:", c); continue
    vo[i:i + n, 0] += v[:n] * l; vo[i:i + n, 1] += v[:n] * r; duck[i:i + n] = 1
k = int(.35 * SR); e = np.clip(np.convolve(duck, np.ones(k) / k, 'same') * 2, 0, 1)
mix = vo * .95 + fx * (1 - .25 * e)[:, None] * .9 + mu * float(opt.get("music-gain", 2.6)) * (1 - .6 * e)[:, None]
mix /= max(1e-9, np.abs(mix).max() / .95)
sf.write(args[1], mix, SR, subtype='PCM_16')
for a in range(0, int(N / SR), 2):
    s = mix[a * SR:(a + 2) * SR].mean(1); print(f"{a:>3}s {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f} dB", end="  |  " if a % 10 < 8 else "\n")
print("\nwrote", args[1])
