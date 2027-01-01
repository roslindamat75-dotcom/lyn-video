"""Muzik piano lembut (asli, numpy sahaja). Guna: python3 muzik_lembut.py out.wav [saat]"""
import sys, wave
import numpy as np
SR = 44100
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
N = int(SR * DUR) + SR * 3
L = np.zeros(N); R = np.zeros(N)
midi = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 68; BEAT = 60 / BPM; BAR = BEAT * 4

def piano(f, d, vel):
    t = np.arange(int(SR * d)) / SR
    env = np.exp(-t * 2.2) * (1 - np.exp(-t * 180))
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (k - 1) * 1.2) for k, a in ((1, 1), (2, .45), (3, .18), (4, .08)))
    return s * env * vel

def pad(f, d):
    t = np.arange(int(SR * d)) / SR
    env = np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.5)
    return sum(np.sin(2 * np.pi * f * det * t) for det in (.997, 1.0, 1.003)) / 3 * env

def put(sig, t, g, pan=0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * g * (1 - pan) ; R[i:i + len(sig)] += sig * g * (1 + pan)

# F - Am - Dm - Bb - F - C - Bb - C  (sayu tapi penuh harapan)
PROG = [(53, [65, 69, 72]), (57, [64, 69, 72]), (50, [65, 69, 74]), (46, [65, 70, 74]),
        (53, [65, 69, 72]), (48, [64, 67, 72]), (46, [62, 65, 70]), (48, [64, 67, 72])]
MEL = [77, 76, 74, 72, 74, 72, 69, 72, 72, 74, 76, 77, 76, 74, 72, 74]
rng = np.random.default_rng(3)
nbars = int(DUR / BAR) + 1
for b in range(nbars):
    t0 = b * BAR; root, ch = PROG[b % len(PROG)]
    put(pad(midi(root), BAR + .5), t0, .05)
    put(piano(midi(root - 12), 3.5, .35), t0, .5)
    for k, m in enumerate([ch[0], ch[1], ch[2], ch[1]] * 2):        # arpeggio lembut
        put(piano(midi(m), 2.5, .16 + .03 * rng.random()), t0 + k * BEAT / 2, .5, pan=(-.3, .3)[k % 2])
    if b >= 2 and b < nbars - 1:                                      # melodi masuk selepas 2 bar
        for k in range(2):
            m = MEL[(b * 2 + k) % len(MEL)]
            put(piano(midi(m), 3, .28), t0 + k * BEAT * 2 + (.0 if k == 0 else .05), .5)

# gema ringkas
for d, g in ((.29, .32), (.53, .22), (.83, .14)):
    i = int(d * SR)
    L[i:] += R[:-i] * g; R[i:] += L[:-i] * g
fade = np.ones(N); fi = int(SR * 3)
end = int(SR * DUR); fade[end - fi:end] = np.linspace(1, 0, fi); fade[end:] = 0
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max())
st = (np.stack([L, R], 1)[:end] / peak * .8 * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('ok', sys.argv[1])
