# Jana muzik latar ceria (bebas hak cipta, dibina sendiri) -> muzik.wav
# 100 BPM, progresi C - G - Am - F, pluck + pad + beat lembut + kesan "ding" pada reveal.
import numpy as np, wave, sys

SR = 44100
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 36.5
REVEAL = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else []
RISER_END = float(sys.argv[3]) if len(sys.argv) > 3 else None
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(3)

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * gain
    L[i:j] += s * (1 - pan) / 1.0 if pan > 0 else s
    R[i:j] += s * (1 + pan) / 1.0 if pan < 0 else s

def tone(m, dur, harm=(1, .5, .25, .12), decay=4.0, att=0.005):
    t = np.arange(int(dur * SR)) / SR
    f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm))
    env = np.minimum(1, t / att) * np.exp(-decay * t)
    return s * env

BEAT = 60 / 100
CH = [[60, 64, 67], [55, 59, 62, 67], [57, 60, 64], [53, 57, 60, 65]]   # C G Am F
BASS = [36, 43, 45, 41]
bar = 4 * BEAT
nbars = int(np.ceil(DUR / bar))
for b in range(nbars):
    c = CH[b % 4]; t0 = b * bar
    # pad
    t = np.arange(int(bar * SR)) / SR
    pad = sum(np.sin(2 * np.pi * hz(m) * t) + .3 * np.sin(2 * np.pi * hz(m) * 2.003 * t) for m in c)
    pad *= np.minimum(1, t / .4) * np.minimum(1, (bar - t) / .3)
    add(pad, t0, gain=.035)
    # bass
    for k in (0, 2):
        add(tone(BASS[b % 4], BEAT * 1.8, harm=(1, .3), decay=2.5, att=.01), t0 + k * BEAT, gain=.22)
    # pluck arpeggio (1/8)
    notes = [m + 12 for m in c]
    for k in range(8):
        m = notes[[0, 1, 2, 1, 0, 2, 1, 2][k] % len(notes)]
        add(tone(m, .5, decay=7), t0 + k * BEAT / 2, pan=(.3 if k % 2 else -.3), gain=.11)
    # beat lembut bermula bar ke-2
    if b >= 1:
        for k in range(4):
            tk = t0 + k * BEAT
            if k in (0, 2):  # kick
                tt = np.arange(int(.25 * SR)) / SR
                kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-30 * tt)) * tt) * np.exp(-12 * tt)
                add(kick, tk, gain=.35)
            else:            # clap lembut
                tt = np.arange(int(.15 * SR)) / SR
                add(rng.standard_normal(len(tt)) * np.exp(-30 * tt), tk, gain=.04)
            sh = np.arange(int(.06 * SR)) / SR  # shaker
            add(np.diff(rng.standard_normal(len(sh) + 1)) * np.exp(-60 * sh), tk + BEAT / 2, gain=.03)

# riser sebelum juara
if RISER_END:
    d = 1.6; tt = np.arange(int(d * SR)) / SR
    noise = np.diff(rng.standard_normal(len(tt) + 1))
    add(noise * (tt / d) ** 2, RISER_END - d, gain=.06)
# "ding" pada setiap reveal
for r in REVEAL:
    for m, dt in ((84, 0), (88, .07), (91, .14)):
        add(tone(m, 1.5, harm=(1, .4, .1), decay=3), r + dt, gain=.12)

mix = np.stack([L, R], 1)
t = np.arange(N) / SR
mix *= np.minimum(1, t / .6)[:, None] * np.minimum(1, (DUR - t) / 2.0)[:, None]
mix /= np.abs(mix).max() / 0.8
with wave.open('muzik.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('Siap muzik.wav', DUR, 's')
