"""
sfx_lib.py · synthesized sound effects and score, no samples or licences needed.

    from sfx_lib import *
    tl = Timeline(53.6)                       # one stereo bus per stem
    fx = tl.stem('fx'); mu = tl.stem('music')
    fx.add(pop(), 8.15, .22, pan=.45)         # (signal, time s, gain, pan -1..1)
    roll(fx, 7.7)                              # clock-digit roll; patter(fx, a, b, step) for typing
    for t0, m in ...: mu.add(mbox(mtof(m)), t0, .05)
    tl.write('out')                            # out/fx.wav, out/music.wav (shared peak scaling + light reverb)

Palette that worked: pop/bloop for UI cards, keystroke for typing (screenlife), kick/clap/hat/b808/crash/riser for beat-driven films, piano for quiet scores, whoosh for moves, tick patter for typing, bell pairs for
"done" chimes, knock for a mascot tapping glass/wood, marimba for daytime groove, mbox (music box) for
night, pad for sustained chords, alarm for an alarm clock, shh, squeak (cute yawn), ambience room tone.
Leave deliberate silences (drop the music) on the comic/tension beats; they carry the edit.
"""
import os, wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt

SR = 48000
rng = np.random.default_rng(3)
tt = lambda d: np.arange(int(d * SR)) / SR
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(d, a=.005, curve=6.0):
    t = tt(d); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-curve * t / d)
def sweep(f0, f1, d): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d)) / SR)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, btype='high', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, btype='low', fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))

def pop(f0=700, f1=1100, d=.09): return sweep(f0, f1, d) * env(d, .002, 7)
def bloop(f0=320, f1=640, d=.14): return sweep(f0, f1, d) * np.sin(np.pi * np.minimum(1, tt(d) / d)) ** 1.5
def blip(f, d=.11): t = tt(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)) * env(d, .002, 10)
def thud(d=.18, f=95): s = sweep(f * 1.8, f, d) * env(d, .002, 9); return s + lp(noise(d), 900) * env(d, .001, 30) * .4
def click(): d = .025; return hp(noise(d), 2500) * env(d, .0005, 40)
def tick(f=2400, d=.03):
    s = np.sin(2 * np.pi * f * tt(d)) * env(d, .0005, 25); c = click(); n = min(len(s), len(c)); s[:n] += .5 * c[:n]; return s
def bell(f, d=1.2):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-4 * t) + .45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-7 * t)
            + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-11 * t)) * np.minimum(1, t / .003)
def marimba(f, d=.32):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-9 * t) + .28 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-26 * t)
            + .1 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-60 * t)) * np.minimum(1, t / .002)
def mbox(f, d=1.4):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) + .35 * np.sin(6 * np.pi * f * t) * np.exp(-9 * t)
            + .12 * np.sin(2 * np.pi * f * 5.2 * t) * np.exp(-16 * t)) * np.minimum(1, t / .0015)
def pbass(f, d=.2): t = tt(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-12 * t) * np.minimum(1, t / .004)
def pad(midis, d, g=.02):
    t = tt(d); s = sum(np.sin(2 * np.pi * mtof(m) * t + ph) for m, ph in zip(midis, (0, 1.3, 2.1, 2.9)))
    return lp(s, 900) * np.minimum(1, t / .6) * np.clip((d - t) / .8, 0, 1) * g
def whoosh(d, lo0, hi0, lo1, hi1, shape='up'):
    n = noise(d); out = np.zeros_like(n); seg = int(.02 * SR)
    for k in range(0, len(n), seg):
        u = k / len(n); lo = lo0 + (lo1 - lo0) * u; hi = hi0 + (hi1 - hi0) * u
        out[k:k + seg] = bp(n[max(0, k - 2000):k + seg], lo, hi)[-len(n[k:k + seg]):]
    x = tt(d) / d; e = np.sin(np.pi * x) ** 2 if shape == 'mid' else (x ** 2 if shape == 'up' else (1 - x) ** 2)
    return out * e
def knock(f=1.0, glass=False):
    d = .22; t = tt(d); parts = [(180, 40), (420, 55), (760, 80)] if not glass else [(900, 18), (2100, 26), (3400, 34), (5200, 40)]
    s = sum(np.sin(2 * np.pi * fr * f * t) * np.exp(-dc * t) for fr, dc in parts) / len(parts)
    return (s + bp(noise(d), 900, 3200) * np.exp(-90 * t) * .6) * np.minimum(1, t / .0008)
def buzz(f=150, d=.35):
    t = tt(d); s = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t)
    return lp(s, 900) * (.5 + .5 * np.sin(2 * np.pi * 22 * t)) * np.sin(np.pi * t / d)
def shh(d=.5): x = tt(d) / d; return bp(noise(d), 2600, 7500) * np.sin(np.pi * np.minimum(1, x * 1.6)) ** 2 * (1 - x)
def squeak(f0=700, f1=380, d=.42):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d) * (1 + .03 * np.sin(2 * np.pi * 9 * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.2


# ---- drum kit, piano and risers (beat-driven films, screenlife scores) ----
def mixs(*xs):
    """sum signals of different lengths"""
    n = max(len(x) for x in xs); out = np.zeros(n)
    for x in xs: out[:len(x)] += x
    return out
def kick(d=.4, f0=150, f1=46):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 26)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5) + lp(noise(d), 4000) * np.exp(-t * 180) * .35
def clap(d=.32):
    x = np.zeros(int(d * SR)); n = hp(noise(d), 900)
    for o in (0, .011, .022):
        i = int(o * SR); e = np.exp(-tt(d - o) * (60 if o < .02 else 11)); x[i:] += bp(n[: len(e)] * e, 900, 5200)
    return x
def hat(d=.05, open_=False):
    d = .26 if open_ else d; return hp(noise(d), 7000) * env(d, .001, 8 if open_ else 14)
def crash(d=1.8): return hp(noise(d), 4500) * env(d, .002, 4.2)
def b808(m, d=.9):
    t = tt(d); f = mtof(m) * (1 + .6 * np.exp(-t * 35)); x = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) / np.tanh(2.2)
    return lp(x, 700) * np.minimum(1, t / .004) * np.exp(-t * 1.8)
def riser(d, lo=400, hi=7000):
    n = noise(d + .1); out = np.zeros(int(d * SR)); seg = int(.02 * SR)
    for i in range(0, len(out), seg):
        k = i / len(out); f = lo * (hi / lo) ** k
        out[i:i + seg] = bp(n[i:i + seg + 2000], f * .7, min(f * 1.3, 20000))[:len(out[i:i + seg])]
    return out * (tt(d) / d) ** 2
def piano(f, d=2.2, bright=1.0):
    t = tt(d); x = np.zeros_like(t)
    for k, (a, dec) in enumerate([(1, 2.2), (.45, 3.4), (.22, 4.6), (.1, 6.0), (.05, 7.5)], 1):
        x += a * bright ** (k - 1) * np.sin(2 * np.pi * f * k * t * (1 + .0007 * k)) * np.exp(-dec * t)
    return (x + lp(noise(d), 3000) * np.exp(-t * 80) * .08) * np.minimum(1, t / .004)
def keystroke(rng=None, back=False):
    """one keyboard key: noise click + tiny pitched tick + body"""
    rng = rng or np.random.default_rng(); d = .03; f = rng.uniform(1700, 2600) * (.75 if back else 1)
    return mixs(hp(noise(d), 1800) * env(d, .0005, 30) * .8 + np.sin(2 * np.pi * f * tt(d)) * env(d, .0005, 40) * .25, thud(.04, 140) * .25)


class Stem:
    def __init__(self, n): self.L = np.zeros(n); self.R = np.zeros(n); self.n = n
    def add(self, sig, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if i >= self.n or i < 0: return
        sig = sig[: self.n - i] * g; l = np.cos((pan + 1) * np.pi / 4) * 1.414; r = np.sin((pan + 1) * np.pi / 4) * 1.414
        self.L[i:i + len(sig)] += sig * l; self.R[i:i + len(sig)] += sig * r


def roll(st, t0, d=.35, g=.05):
    for k, x in enumerate(np.arange(0, d, .028)): st.add(tick(2800 + 200 * (k % 3), .018), t0 + x, g * (.6 + .4 * (1 - x / d)), .1)
def patter(st, a, b, step=.07, g=.035, f=2600):
    for k, t0 in enumerate(np.arange(a, b, step)): st.add(tick(f + (k % 2) * 300, .02), t0, g, -.2 + .4 * ((k * 7) % 5) / 5)
def alarm(st, t0, d=1.0, g=.1, pan=.5):
    for k, x in enumerate(np.arange(0, d, 1 / 22)): st.add(bell(1850 if k % 2 else 2150, .09), t0 + x, g, pan)
def chime(st, notes, t0, g=.06, gap=.06, d=1.2, pan=.2):
    for k, m in enumerate(notes): st.add(bell(mtof(m), d), t0 + k * gap, g, pan)
def ambience(st, a, b, cut=600, g=.05):
    d = b - a; e = np.minimum(1, tt(d) / .15) * np.clip((d - tt(d)) / .15, 0, 1); st.add(lp(noise(d), cut) * g * e, a)


def reverb(x, wet=.13):
    out = np.zeros_like(x)
    for D, g in [(1557, .78), (1617, .77), (1491, .79), (1422, .8)]:
        a = np.zeros(D + 1); a[0] = 1; a[D] = -g; out += lfilter([1], a, x)
    out /= 4
    for D, g in [(225, .5), (556, .5)]:
        b = np.zeros(D + 1); b[0] = -g; b[D] = 1; a = np.zeros(D + 1); a[0] = 1; a[D] = -g; out = lfilter(b, a, out)
    return x * (1 - wet) + lp(out, 5000) * wet


class Timeline:
    def __init__(self, dur): self.dur = dur; self.n = int(SR * dur); self.stems = {}
    def stem(self, name): self.stems[name] = self.stems.get(name) or Stem(self.n); return self.stems[name]
    def write(self, out='out', wet={'music': .2}):
        os.makedirs(out, exist_ok=True)
        pk = max(max(np.abs(s.L).max(), np.abs(s.R).max()) for s in self.stems.values()) or 1
        fade = np.clip((self.dur - np.arange(self.n) / SR) / .8, 0, 1)
        for name, s in self.stems.items():
            w = wet.get(name, .13); st = np.stack([reverb(s.L, w) * fade, reverb(s.R, w + .05) * fade], 1) * (.8 / pk)
            with wave.open(f'{out}/{name}.wav', 'wb') as f:
                f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
            print('wrote', f'{out}/{name}.wav')
