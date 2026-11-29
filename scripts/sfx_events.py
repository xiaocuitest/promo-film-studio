#!/usr/bin/env python3
"""
sfx_events.py · events.json (from export_events.py) → fx stem whose sounds land on the exact frame.
  python3 sfx_events.py events.json DUR [--out=out_audio] [--room=0.05]
Writes out_audio/fx.wav. Compose the music stem separately (sfx_lib: piano, pad, mbox, kick/clap/hat…),
then mix: python3 mix.py cues.json out_audio/mix.wav --fx=out_audio/fx.wav --music=out_audio/music.wav
(an empty cues.json `[]` is fine when there is no voice).

Event kinds → sounds (edit PALETTE to taste):
  key / bksp  keyboard            click   mouse click          send   whoosh + blip
  msg         soft bloop          note    notification chime   ding   incoming-message chime
  card        UI pop              done    two-note "done"      flip   clock roll (time jump)
  drawer      panel whoosh        swoosh  window switch        whoosh transition / zoom
  scroll      trackpad patter     cm      small pop (comments) cut    picture cut (soft air + low tap)
  end         (nothing; score handles it)
"""
import json, sys
import numpy as np
from sfx_lib import *

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
if len(args) < 2: sys.exit(__doc__)
EV = json.load(open(args[0])); DUR = float(args[1])
rng = np.random.default_rng(7)
tl = Timeline(DUR); fx = tl.stem('fx')


def mclick(): return mixs(click() * .9, thud(.05, 180) * .5)

PALETTE = {
    'key':    lambda t: fx.add(keystroke(rng), t, rng.uniform(.2, .3), rng.uniform(-.25, .25)),
    'bksp':   lambda t: fx.add(keystroke(rng, back=True), t, .28, .1),
    'click':  lambda t: fx.add(mclick(), t, .42, .15),
    'send':   lambda t: (fx.add(whoosh(.22, 500, 2000, 2500, 7000), t, .18, .2), fx.add(blip(mtof(86), .1), t + .05, .08, .2)),
    'msg':    lambda t: fx.add(bloop(380, 760, .12), t, .14, .4),
    'note':   lambda t: chime(fx, [88, 84], t, .06, .08, 1.2, .5),
    'ding':   lambda t: chime(fx, [81, 88], t, .07, .09, 1.4, -.2),
    'card':   lambda t: fx.add(pop(560, 860, .08), t, .16, -.2),
    'done':   lambda t: chime(fx, [84, 88], t, .045, .05, .9, .3),
    'flip':   lambda t: (roll(fx, t, .22, .05), fx.add(whoosh(.3, 300, 1200, 1500, 6000), t, .1)),
    'drawer': lambda t: fx.add(whoosh(.3, 250, 1000, 900, 3500), t, .14, -.1),
    'swoosh': lambda t: fx.add(whoosh(.45, 200, 900, 1200, 5000), t, .2),
    'whoosh': lambda t: fx.add(whoosh(.55, 300, 1500, 2500, 9000), t, .22),
    'scroll': lambda t: patter(fx, t, t + .45, .045, .03, 1400),
    'cm':     lambda t: fx.add(pop(800, 1200, .06), t, .1, -.1),
    'cut':    lambda t: (fx.add(whoosh(.18, 300, 1200, 600, 2400), t - .06, .07), fx.add(thud(.08, 120), t, .08)),
    'end':    lambda t: None,
}
unknown = set()
for e in EV:
    f = PALETTE.get(e['k'])
    if f: f(e['t'])
    else: unknown.add(e['k'])
ambience(fx, 0, DUR, 700, float(opt.get('room', .05)))
if unknown: print('no sound for event kinds:', sorted(unknown))
tl.write(opt.get('out', 'out_audio'), wet={'fx': .1})
