# Jana kesan bunyi (pop, ding, riser, whoosh, chime) ikut masa EVENTS dari halaman -> sfx.wav
# Guna: python3 sfx.py events.json
import json, sys, wave
import numpy as np

SR = 44100
ev = json.load(open(sys.argv[1]))
N = int(SR * ev['dur'])
out = np.zeros(N)
rng = np.random.default_rng(5)

def add(sig, t0, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * g

def tt(d): return np.arange(int(d * SR)) / SR

def pop(f):
    t = tt(.18)
    s = np.sin(2 * np.pi * (f * (1 + 1.2 * np.exp(-40 * t))) * t) * np.exp(-22 * t)
    return s + .3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-35 * t)

def bell(f, d=1.2, dec=4):
    t = tt(d)
    return sum(a * np.sin(2 * np.pi * f * m * t) for m, a in ((1, 1), (2.01, .35), (3.02, .12))) * np.exp(-dec * t)

def noise_swell(d, up=True):
    t = tt(d); n = rng.standard_normal(len(t))
    n = np.convolve(n, np.ones(6) / 6, 'same')  # lembutkan
    env = (t / d) ** 2 if up else np.sin(np.pi * t / d) ** 2
    return n * env

pops = ev['pop']
for i, t0 in enumerate(pops):
    f = 520 * 2 ** (i / len(pops))           # nada naik ikut kg
    add(pop(f), t0, .55)
# juara 20 kg: boom + kilauan
last = pops[-1]
t = tt(.6); add(np.sin(2 * np.pi * (55 + 60 * np.exp(-12 * t)) * t) * np.exp(-6 * t), last, .9)
for k, f in enumerate((1568, 1976, 2349, 3136)):
    add(bell(f, 1.0, 5), last + .05 + k * .06, .12)
add(noise_swell(1.6), ev['riser'] - 1.6, .10)
for t0 in ev['ding']:
    add(bell(2093, .5, 9), t0, .07)
for t0 in ev['whoosh']:
    add(noise_swell(.55, up=False), t0 - .25, .16)
for t0 in ev['chime']:
    for k, f in enumerate((1047, 1319, 1568)):
        add(bell(f), t0 + k * .08, .16)

out = np.clip(out / max(1e-9, np.abs(out).max()) * .9, -1, 1)
st = np.stack([out, out], 1)
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('Siap sfx.wav', ev['dur'], 's')
