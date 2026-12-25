"""Original background music + SFX for Coach Lyn illustrated videos.
Pure numpy synthesis (no samples) -> royalty-free, own music.
Usage: python3 muzik.py out.wav [warp.json|-] [air|sarapan|snek|promo|rating]   (warp: sync SFX to voice-over timing)
"""
import sys, wave
import numpy as np

SR = 44100
import json
WARP = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != '-' else None
VIDEO = sys.argv[3] if len(sys.argv) > 3 else 'air'
BREAK = {'air': (33, 37.4), 'sarapan': (12.1, 15.9), 'snek': (6.0, 10.3), 'promo': (6.0, 8.45), 'rating': (50.0, 53.0), 'jalan': (7.0, 9.1)}[VIDEO]   # drums drop out (animation time)
BELLS = {'air': (15, 25, 37.5), 'sarapan': (16, 26, 38.5), 'snek': (14, 24, 38.5), 'promo': (8.5, 27, 38.5), 'rating': (14, 36, 54), 'jalan': (11, 29, 40)}[VIDEO]
DUR = WARP['out_dur'] if WARP else {'rating': 60.0}.get(VIDEO, 45.0)
def W(a):
    """animation time -> output time"""
    if not WARP: return a
    A = WARP['anchors']
    if a <= A[0][0]: return A[0][1] - WARP['vo_start']
    for (a0, v0), (a1, v1) in zip(A, A[1:]):
        if a <= a1: return v0 + (v1 - v0) * (a - a0) / (a1 - a0) - WARP['vo_start']
    return A[-1][1] - WARP['vo_start']
BPM = 96
BEAT = 60 / BPM
BAR = BEAT * 4
N = int(SR * DUR)
rng = np.random.default_rng(7)

def buf(): return np.zeros(N)
def midi(m): return 440 * 2 ** ((m - 69) / 12)
def env_adsr(n, a=.01, d=.1, s=.6, r=.2, sus_len=None):
    a, d, r = int(a*SR), int(d*SR), int(r*SR)
    sus = max(0, n - a - d - r)
    return np.concatenate([np.linspace(0, 1, a, False), np.linspace(1, s, d, False), np.full(sus, s), np.linspace(s, 0, r)])[:n]
def onepole_lp(x, fc):
    a = np.exp(-2*np.pi*fc/SR); y = np.empty_like(x); z = 0.0
    for i, v in enumerate(x): z = (1-a)*v + a*z; y[i] = z
    return y
def add(dst, sig, t, gain=1.0, pan=0.0, warp=False):
    if warp: t = W(t)
    i = int(t*SR); j = min(N, i+len(sig))
    if i >= N: return
    dst[0][i:j] += sig[:j-i]*gain*np.sqrt((1-pan)/2)*1.4
    dst[1][i:j] += sig[:j-i]*gain*np.sqrt((1+pan)/2)*1.4

def pluck(f, dur=1.2, bright=.5):
    n = int(SR*dur); p = max(2, int(SR/f))
    buf_ = rng.uniform(-1, 1, p) * 0.8
    buf_ = onepole_lp(np.tile(buf_, 2), 3000+5000*bright)[-p:]
    out = np.empty(n); idx = 0
    for i in range(n):
        v = buf_[idx]; nxt = buf_[(idx+1) % p]
        buf_[idx] = 0.996*0.5*(v+nxt); out[i] = v; idx = (idx+1) % p
    return out * np.linspace(1, 0, n)**1.5

def bell(f, dur=1.4):
    t = np.arange(int(SR*dur))/SR
    s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*f*2*t)*np.exp(-t*6) + .2*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*9)
    return s*np.exp(-t*3.2)*np.minimum(1, t*400)

def pad(freqs, dur):
    t = np.arange(int(SR*dur))/SR; s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):
            ff = f*2**(det/12)
            s += np.sin(2*np.pi*ff*t) + .3*np.sin(2*np.pi*2*ff*t) + .12*np.sin(2*np.pi*3*ff*t)
    s /= len(freqs)*3
    return s*env_adsr(len(t), a=.6, d=.3, s=.85, r=.8)*(1+.08*np.sin(2*np.pi*.3*t))

def bass(f, dur):
    t = np.arange(int(SR*dur))/SR
    return (np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*2*f*t))*env_adsr(len(t), .005, .15, .5, .1)

def kick():
    t = np.arange(int(SR*.35))/SR
    f = 50 + 90*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*11)

def noise_hit(dur, fc, decay, hp=True):
    n = rng.uniform(-1, 1, int(SR*dur))
    if hp: n = n - onepole_lp(n, fc)
    else: n = onepole_lp(n, fc)
    t = np.arange(len(n))/SR
    return n*np.exp(-t*decay)

def clap():
    s = np.zeros(int(SR*.25))
    for k, g in ((0, .7), (.012, .6), (.024, 1)):
        h = noise_hit(.25, 1200, 28); i = int(k*SR); s[i:] += h[:len(s)-i]*g
    return s*.5

# ---------- harmony: F  Dm  Bb  C  (warm, happy, gentle) ----------
CH = [[53, 57, 60, 65], [50, 57, 62, 65], [46, 58, 62, 65], [48, 55, 60, 64]]
ROOT = [41, 38, 46, 36]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]

music = [buf(), buf()]
nbars = int(DUR/BAR)+1
for b in range(nbars):
    t0 = b*BAR
    if t0 >= DUR: break
    c = CH[b % 4]
    end_section = t0 >= DUR - 2.6
    # pad
    add(music, pad([midi(m) for m in c[1:]], BAR+.8), t0, .16)
    # pluck arpeggio (8ths), octave up
    for k in range(8):
        tt = t0 + k*BEAT/2
        if tt >= DUR-1.0: break
        m = c[ARP[k]] + 12
        add(music, pluck(midi(m), 1.0, .4 + .3*(k % 2 == 0)), tt, .22 if k % 2 == 0 else .16, pan=(-.35 if k % 2 else .35))
    # bass
    if t0 >= BAR*1 and not (W(BREAK[0]) <= t0 < W(BREAK[1])):
        for k in (0, 2.5):
            add(music, bass(midi(ROOT[b % 4]), BEAT*1.3), t0 + k*BEAT, .27)
    # drums: in from bar 1, breakdown during "tabiat" 33-37.5
    breakdown = W(BREAK[0]) <= t0 < W(BREAK[1])
    if t0 >= BAR*1 - .01 and not breakdown and not end_section:
        for k in range(4):
            tt = t0 + k*BEAT
            if k in (0, 2): add(music, kick(), tt, .4)
            if k in (1, 3) and t0 >= 15: add(music, clap(), tt, .22)
            add(music, noise_hit(.06, 6000, 70), tt + BEAT/2, .09, pan=.3)
            add(music, noise_hit(.04, 7000, 90), tt + BEAT*.75, .05, pan=-.3)

# bell melody (hook motif) on the "3 cara" section and CTA
MEL = [(0, 72), (.5, 74), (1, 77), (2, 76), (2.5, 74), (3, 72)]
for start in BELLS:
    for bt, m in MEL:
        add(music, bell(midi(m)), W(start) + bt*BEAT, .14, pan=.15)
# final chord ring-out
add(music, pad([midi(m) for m in (57, 60, 65, 69)], 3.0), DUR - 2.7, .2)
for i, m in enumerate((65, 69, 72, 77)):
    add(music, bell(midi(m), 2.2), DUR - 2.5 + i*.09, .12)

# ---------- SFX synced to animation (see air/index.html timings) ----------
sfx = [buf(), buf()]
_add = add
def add(dst, sig, t, gain=1.0, pan=0.0, warp=True): _add(dst, sig, t, gain, pan, warp=(warp and dst is sfx))
def pop_s(f=900):
    t = np.arange(int(SR*.12))/SR
    fr = f*(1+1.2*np.exp(-t*60)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*35)
def whoosh(dur=.45):
    n = rng.uniform(-1, 1, int(SR*dur)); t = np.arange(len(n))/SR
    sweep = np.empty_like(n); z = 0.0
    for i, v in enumerate(n):
        fc = 300 + 3500*np.sin(np.pi*t[i]/dur); a = np.exp(-2*np.pi*fc/SR); z = (1-a)*v + a*z; sweep[i] = z
    return sweep*np.sin(np.pi*t/dur)**2*2.2
def ding(f): return bell(f, .8)
def click(): return noise_hit(.025, 3000, 220)
def bubble():
    s = np.zeros(int(SR*.12)); t = np.arange(len(s))/SR
    f = 500 + 1600*t/.12; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)

if VIDEO == 'air':
    for t in (3.2, 5.5, 10, 15, 33, 37.5): add(sfx, pop_s(760), t, .25)          # titles
    for t in (5.45, 9.95, 14.95, 32.95, 37.45): add(sfx, whoosh(), t-.15, .22)     # scene changes
    for i in range(8): add(sfx, pop_s(700+i*60), 3.3+i*.07, .09, pan=-.4+i*.1)     # 8 glasses
    add(sfx, ding(midi(84)), 4.2, .12)                                               # 2/8 ?
    for i in range(3): add(sfx, pop_s(620+i*90), 5.6+i*.35, .16)                     # busy cards
    add(sfx, pop_s(500), 6.9, .14)
    add(sfx, noise_hit(.18, 800, 18, hp=False), 12.3, .35); add(sfx, noise_hit(.18, 800, 18, hp=False), 12.5, .35)  # X stamp
    add(sfx, ding(midi(88)), 13.0, .14)                                              # HAUS ✓
    for i in range(3): add(sfx, pop_s(720+i*80), 15.35+i*.3, .16)                    # preview tiles
    for t in (17.6, 22.6, 27.6): add(sfx, whoosh(.35), t-.1, .16); add(sfx, pop_s(980), t, .2)  # step numbers
    for k in range(14): add(sfx, bubble(), 19.2+k*.16+rng.uniform(0, .05), .05, pan=rng.uniform(-.5, .5))  # glass fills
    for i in range(4): add(sfx, ding(midi(79+[0, 2, 4, 7][i])), 29.6+i*.85, .1)      # time marks ✓
    for i in range(7): add(sfx, ding(midi([72, 74, 76, 77, 79, 81, 84][i])), 33.9+i*.28, .09)  # 7-day streak
    for t in (34.6, 35.2, 35.9): add(sfx, pop_s(1100), t, .1)                        # leaves
    for i in range(5): add(sfx, click(), 40.6+i*.18, .25)                            # typing SIHAT
    add(sfx, whoosh(.3), 41.6, .2); add(sfx, pop_s(1200), 42.3, .2)                  # send + heart
    add(sfx, pop_s(880), 43.7, .18)                                                  # follow chip
elif VIDEO == 'sarapan':
    for t in (3, 6, 16, 34, 38.5): add(sfx, pop_s(760), t, .25)               # titles
    for t in (5.95, 15.95, 33.95, 38.45): add(sfx, whoosh(), t-.15, .22)      # scene changes
    for k in range(10): add(sfx, click(), 0.4+k*.12, .12)                       # alarm ring
    add(sfx, ding(midi(91)), 0.4, .12); add(sfx, pop_s(520), 0.5, .14)
    add(sfx, pop_s(900), 3.3, .2)                                               # speech bubble
    for i, t in enumerate((6.15, 7.5, 8.9, 10.4)): add(sfx, pop_s(640+i*70), t, .18)  # cycle cards
    add(sfx, noise_hit(.3, 300, 9, hp=False), 7.6, .3)                          # GRRR
    add(sfx, pop_s(420), 12.4, .16)                                             # tired
    add(sfx, whoosh(.7), 15.3, .3); add(sfx, ding(midi(84)), 15.7, .14)         # colour returns
    for i in range(3): add(sfx, pop_s(720+i*80), 16.3+i*.3, .16)                # preview tiles
    for t in (19, 24, 29): add(sfx, whoosh(.35), t-.1, .16); add(sfx, pop_s(980), t, .2)  # step numbers
    add(sfx, ding(midi(86)), 21.6, .12); add(sfx, pop_s(820), 22.2, .16)         # plate + chip
    add(sfx, whoosh(.4), 24.2, .14)                                             # plate flip
    for t in (25.0, 26.4, 26.8, 27.3): add(sfx, pop_s(700), t+.3, .18)          # food drops
    add(sfx, noise_hit(.08, 900, 40, hp=False), 30.8, .4)                       # lid click
    add(sfx, whoosh(.6), 31.6, .18); add(sfx, ding(midi(88)), 32.3, .14)        # night -> day
    for t in (34.8, 35.2): add(sfx, pop_s(880), t, .16)                         # result chips
    for i in range(5): add(sfx, click(), 41.6+i*.18, .25)                       # typing SIHAT
    add(sfx, whoosh(.3), 42.6, .2); add(sfx, pop_s(1200), 43.3, .2)             # send + heart
    add(sfx, pop_s(880), 44.3, .18)                                             # follow chip

elif VIDEO == 'snek':
    for t in (6, 10.3, 14, 32.5, 38.5): add(sfx, pop_s(760), t, .25)          # titles
    for t in (5.95, 13.95, 32.45, 38.45): add(sfx, whoosh(), t-.15, .22)      # scene changes
    add(sfx, whoosh(.5), 1.1, .2); add(sfx, ding(midi(96)), 1.5, .07)          # fridge door + light
    for i, t in enumerate((4.85, 5.1, 5.35)): add(sfx, pop_s(820+i*90), t, .18)  # comments
    add(sfx, whoosh(.3), 8.7, .14)                                             # strike line
    add(sfx, noise_hit(.2, 700, 16, hp=False), 8.95, .4)                       # BUKAN stamp
    add(sfx, pop_s(600), 10.6, .16)                                            # balance appears
    add(sfx, whoosh(.5), 12.2, .18); add(sfx, ding(midi(84)), 12.7, .13)      # balance tips
    for i in range(3): add(sfx, pop_s(700+i*80), 14.3+i*.3, .16)              # old snacks
    for t in (16.5, 21.5, 26.5): add(sfx, whoosh(.35), t-.1, .16); add(sfx, pop_s(980), t, .2)  # step numbers
    for t in (18.6, 23.6, 28.6): add(sfx, whoosh(.45), t, .2); add(sfx, ding(midi(88)), t+.7, .13); add(sfx, pop_s(1100), t+.85, .14)  # flip + check
    add(sfx, pop_s(820), 32.7, .18); add(sfx, ding(midi(86)), 33.6, .12)      # small plate
    add(sfx, pop_s(560), 35.4, .16); add(sfx, noise_hit(.18, 800, 18, hp=False), 36.1, .3); add(sfx, noise_hit(.18, 800, 18, hp=False), 36.3, .3)  # bag + X
    for i in range(5): add(sfx, click(), 41.6+i*.18, .25)                      # typing SIHAT
    add(sfx, whoosh(.3), 42.6, .2); add(sfx, pop_s(1200), 43.3, .2)            # send + heart
    add(sfx, pop_s(880), 44.3, .18)                                            # follow chip
elif VIDEO == 'promo':
    for t in (3, 6, 11, 27, 38.5): add(sfx, pop_s(760), t, .25)               # titles
    for t in (5.95, 10.95, 26.95, 38.45): add(sfx, whoosh(), t-.15, .22)      # scene changes
    for i in range(3): add(sfx, pop_s(640+i*90), 0.4+i*.15, .14)              # orbit icons
    add(sfx, whoosh(.4), 3.1, .18); add(sfx, noise_hit(.2, 700, 16, hp=False), 4.45, .38)  # diet card + stamp
    add(sfx, pop_s(1000), 6.5, .16)                                            # heart
    add(sfx, whoosh(.8), 8.2, .3); add(sfx, pop_s(520), 8.6, .3)               # HERO badge spins in
    for i, m in enumerate((79, 84, 88, 91)): add(sfx, ding(midi(m)), 8.75+i*.09, .12)  # sparkle
    add(sfx, pop_s(900), 9.05, .2)                                             # ribbon
    for r, w in enumerate((13.6, 18.1, 22.6)):
        add(sfx, pop_s(760), w, .16)
        for d in range(7): add(sfx, ding(midi([72, 74, 76, 77, 79, 81, 84][d] + (0 if r != 2 else 5))), w + (1.4 + d*.32 if r == 2 else 1.6 + d*.25) - 2.6 + 2.6 - (0), .07)
    for t in (27.5, 28.6, 29.6, 31.0): add(sfx, pop_s(1050), t, .16)          # chat bubbles
    for t in (27.4, 29.8, 32.5): add(sfx, ding(midi(86)), t, .1)               # chips
    for i in range(5): add(sfx, click(), 41.6+i*.18, .25)                      # typing SIHAT
    add(sfx, whoosh(.3), 42.6, .2); add(sfx, pop_s(1200), 43.3, .2)            # send + heart
    add(sfx, pop_s(880), 44.3, .18)                                            # final chip
elif VIDEO == 'jalan':
    for t in (7, 11, 19, 29, 35, 40): add(sfx, pop_s(760), t, .25)            # titles
    for t in (6.95, 10.95, 18.95, 28.95, 34.95, 39.95): add(sfx, whoosh(), t-.15, .22)  # scene changes
    add(sfx, pop_s(1000), 3.6, .2); add(sfx, pop_s(820), 4.7, .16)             # ? + chip
    add(sfx, whoosh(.5), 9.0, .22); add(sfx, ding(midi(88)), 9.8, .12)         # needle swing
    add(sfx, whoosh(.4), 12.2, .16)                                            # speed up
    add(sfx, ding(midi(84)), 14.85, .12); add(sfx, pop_s(520), 16.65, .16)     # boleh / tak boleh
    for i in range(20): add(sfx, click(), 22.8+i*.29, .07+.07*(i % 4 == 3))    # interval blocks
    for t in (22.8, 24.3, 26.0): add(sfx, pop_s(880), t, .16)                 # labels
    for i in range(10): add(sfx, ding(midi([72, 74, 76, 77, 79, 81, 83, 84, 86, 88][i])), 31.4+i*.22, .07)  # ring
    for t in (35.2, 35.9, 36.7): add(sfx, pop_s(760+(t-35)*200), t, .18)      # tiles
    for i in range(5): add(sfx, click(), 42.0+i*.16, .25)                      # typing SIHAT
    add(sfx, whoosh(.3), 42.9, .2); add(sfx, pop_s(1200), 43.4, .2)            # send + heart
    add(sfx, pop_s(880), 44.2, .18)                                            # final chip
elif VIDEO == 'rating':
    for t in (4, 9, 14, 19, 25, 31, 36, 41, 45, 54): add(sfx, pop_s(760), t, .22)  # titles
    for t in (3.95, 8.95, 13.95, 18.95, 24.95, 30.95, 35.95, 40.95, 44.95, 49.95, 53.95): add(sfx, whoosh(), t-.15, .2)
    add(sfx, whoosh(.4), 0.1, .2); add(sfx, ding(midi(72)), 1.0, .12)        # card 1, 1 star
    add(sfx, whoosh(.4), 2.2, .2)
    for i in range(4): add(sfx, ding(midi([76, 79, 83, 84][i])), 3.0+i*.12, .1)  # 4 stars
    add(sfx, pop_s(900), 6.9, .3); add(sfx, noise_hit(.12, 2500, 30), 5.6, .35); add(sfx, pop_s(1100), 6.0, .2)  # shutter + card
    for i, t in enumerate((10.9, 11.6, 12.3, 12.9)): add(sfx, pop_s(700+i*90), t, .18)  # stat tiles
    for i in range(5): add(sfx, ding(midi([72, 74, 76, 79, 84][i])), 14.3+i*.32, .12)  # 5 stars
    for k in range(18): add(sfx, click(), 16.5+k*.11, .12)                    # comment typing
    add(sfx, pop_s(420), 20.0, .2); add(sfx, pop_s(380), 22.0, .2)            # rings uh-oh
    add(sfx, whoosh(.6), 25.6, .25); add(sfx, ding(midi(86)), 26.4, .13)      # flip
    for t in (26.4, 26.9, 27.4, 28.0, 28.3): add(sfx, pop_s(900), t, .15)
    add(sfx, pop_s(450), 33.3, .2); add(sfx, pop_s(420), 33.7, .2)            # karbo rings
    add(sfx, whoosh(.5), 36.1, .25); add(sfx, noise_hit(.4, 4000, 6), 36.7, .15)  # cards + confetti
    for i, m in enumerate((72, 76, 79, 84, 88)): add(sfx, ding(midi(m)), 36.7+i*.08, .1)
    for t in (37.0, 38.4, 39.6): add(sfx, pop_s(1000), t, .16)
    for t in (41.1, 42.1, 43.2): add(sfx, whoosh(.3), t, .14); add(sfx, pop_s(600), t+.35, .16)  # polaroids
    for t in (45.4, 47.4, 48.4): add(sfx, ding(midi(88)), t, .1)              # badges
    add(sfx, ding(midi(84)), 51.2, .1); add(sfx, ding(midi(88)), 51.7, .1); add(sfx, pop_s(1100), 53.3, .14)  # lesson + leaf
    for i in range(5): add(sfx, click(), 56.0+i*.16, .25)                      # typing SIHAT
    add(sfx, whoosh(.3), 56.8, .2); add(sfx, pop_s(1200), 57.4, .2); add(sfx, pop_s(880), 58.4, .18)
# ---------- mix ----------
mix = np.stack(music)*.85 + np.stack(sfx)
fade = np.ones(N); fl = int(SR*1.8); fade[-fl:] = np.linspace(1, 0, fl)**1.5
mix *= fade
fi = int(SR*.3); mix[:, :fi] *= np.linspace(0, 1, fi)
mix = np.tanh(mix*1.1)/np.tanh(1.1)
mix /= np.max(np.abs(mix))/0.89
out = (mix.T*32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('ok', sys.argv[1])
