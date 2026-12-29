# Score, sound design and voice mix for the "Get noticed" ad (34.8 s).
import numpy as np, subprocess, os, json
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; END = 34.8; N = int(END * SR); rng = np.random.default_rng(11)
at = lambda t: int(t * SR); T = np.arange(N) / SR
def nf(n):
    m = {'C': -9, 'C#': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}
    return 440 * 2 ** ((m[n[:-1]] + (int(n[-1]) - 4) * 12) / 12)
lp = lambda s, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), s)
hp = lambda s, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), s)
bp = lambda s, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), s)
def add(buf, sig, t, g=1.0):
    i = at(t)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
def env(n, a, r):
    e = np.ones(n); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai); ri = min(n, int(r * SR)); e[n - ri:] *= np.linspace(1, 0, ri); return e
IR = rng.standard_normal(int(2.6 * SR)) * np.exp(-np.linspace(0, 7, int(2.6 * SR))); IR = lp(IR, 5500); IR /= np.abs(IR).sum() ** .5 * 6
verb = lambda s, m: s * (1 - m) + fftconvolve(s, IR)[:len(s)] * m
def piano(n, dur=3.0, v=.4):
    f = nf(n); k = int(dur * SR); t = np.arange(k) / SR
    return sum(a * np.sin(2 * np.pi * f * h * (1 + .0006 * h) * t) * np.exp(-t * (1.8 + h)) for h, a in [(1, 1), (2, .42), (3, .2), (4, .1)]) * np.minimum(1, t / .004) * v
def pad(notes, dur, att=1, rel=1, cut=1500, v=.15):
    k = int(dur * SR); t = np.arange(k) / SR; s = np.zeros(k)
    for n in notes:
        for d in (-.005, .006): s += 2 * ((nf(n) * (1 + d) * t + rng.random()) % 1) - 1
    return lp(s, cut, 4) * env(k, att, rel) * v / len(notes)
def kick(v=.8):
    k = int(.45 * SR); t = np.arange(k) / SR; f = 45 + 110 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * v
def clap(v=.3):
    k = int(.25 * SR); t = np.arange(k) / SR; s = bp(rng.standard_normal(k), 900, 4000)
    e = np.exp(-t * 26) + .6 * np.exp(-np.maximum(0, t - .012) * 30) * (t > .012) + .4 * np.exp(-np.maximum(0, t - .024) * 30) * (t > .024)
    return s * e * v
def shaker(v=.06):
    k = int(.07 * SR); return hp(rng.standard_normal(k), 6500) * np.exp(-np.arange(k) / SR * 60) * v
def click(v=.12):  # phone key tap
    k = int(.03 * SR); return bp(rng.standard_normal(k), 2000, 7000) * np.exp(-np.arange(k) / SR * 220) * v
def ding(f=1568, v=.22):  # notification
    k = int(.9 * SR); t = np.arange(k) / SR
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 6) * v
def bell(v=.25):  # shop door bell
    k = int(1.6 * SR); t = np.arange(k) / SR; s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(2093, 3), (2637, 3.5), (3520, 5), (4186, 6)])
    return s * v * (1 + .3 * np.sin(2 * np.pi * 9 * t))
def whoosh(dur=.5, v=.2):
    k = int(dur * SR); t = np.linspace(0, 1, k); s = bp(rng.standard_normal(k), 500, 5000) * np.sin(np.pi * t) ** 2; return s * v
def riser(dur, v=.22):
    k = int(dur * SR); t = np.linspace(0, 1, k); return (lp(hp(rng.standard_normal(k), 400), 7000) * t ** 2.5 + np.sin(2 * np.pi * np.cumsum(220 + 900 * t ** 2) / SR) * t ** 3 * .25) * v
def boom(v=.9):
    k = int(2.5 * SR); t = np.arange(k) / SR; f = 28 + 40 * np.exp(-t * 6); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8) + lp(rng.standard_normal(k), 800) * np.exp(-t * 14) * .5) * v

mus = np.zeros(N); sfx = np.zeros(N)
# 1) the empty shop: rain and a lonely piano in A minor
rain = lp(hp(rng.standard_normal(at(7.9)), 600), 5000) * .05 * env(at(7.9), .6, 1.2); add(sfx, rain, 0)
add(mus, pad(['A2', 'E3', 'A3'], 8.3, 1.5, 1.0, 800, .32), 0)
for t, n, v in [(.6, 'A4', .34), (1.4, 'E4', .26), (2.2, 'C5', .3), (3.0, 'B4', .26), (4.4, 'A4', .3), (5.2, 'E4', .26), (6.0, 'G4', .3), (6.8, 'C5', .3)]:
    add(mus, piano(n, 3, v), t)
# 2) the phone: a soft pulse, taps, typing
beat = 60 / 100
for i in range(int((18.0 - 7.9) / beat)):
    tt = 7.9 + i * beat; add(sfx, kick(.35), tt)
    add(mus, piano(['A4', 'C5', 'E5', 'C5'][i % 4] if i < 8 else ['F4', 'A4', 'C5', 'A4'][i % 4], 1.2, .16), tt + beat / 2)
add(mus, pad(['A2', 'C3', 'E3'], 5.0, .8, .6, 1200, .18), 7.9); add(mus, pad(['F2', 'A2', 'C3'], 5.4, .6, .3, 1400, .2), 12.8)
add(sfx, click(.3), 8.95); add(sfx, whoosh(.4, .16), 9.45)
for k in range(60):  # typing, bursty
    tt = 9.7 + k * .085 + rng.random() * .03
    if tt < 13.2 and not (11.0 < tt < 11.3): add(sfx, click(.07 + rng.random() * .05), tt)
for tt in (13.45, 13.95, 14.5): add(sfx, ding(1318, .12), tt); add(sfx, click(.18), tt - .02)
add(sfx, click(.25), 15.35); add(sfx, whoosh(.6, .14), 15.4)
add(sfx, ding(2093, .18), 16.2); add(sfx, ding(2637, .14), 16.32)
add(sfx, riser(1.6, .22), 16.4); mus[at(17.85):at(18.0)] *= np.linspace(1, 0, at(18.0) - at(17.85))
# 3) twenty-one days later
add(sfx, boom(.85), 18.0)
for i in range(16): add(sfx, click(.05 + .01 * i), 18.05 + i * .08)
add(sfx, whoosh(.5, .2), 19.75)
# 4) the shop takes off: a bright groove in C major at 112 bpm
b = 60 / 112; prog = [['C3', 'E3', 'G3', 'C4'], ['G2', 'D3', 'G3', 'B3'], ['A2', 'E3', 'A3', 'C4'], ['F2', 'C3', 'F3', 'A3']]
t0 = 20.0; nbeats = int((30.25 - t0) / b)
for i in range(nbeats):
    tt = t0 + i * b; ch = prog[(i // 4) % 4]
    add(sfx, kick(.7), tt)
    if i % 2 == 1: add(sfx, clap(.26), tt)
    for s in range(4): add(sfx, shaker(.05 if s % 2 else .035), tt + s * b / 4)
    bn = nf(ch[0]); k = int(b * .9 * SR); tb = np.arange(k) / SR
    add(mus, lp((np.sin(2 * np.pi * bn * tb) + .35 * np.sin(4 * np.pi * bn * tb)) * np.exp(-tb * 3) * .45, 500), tt)
    if i % 2 == 0:
        for n in ch[1:]: add(mus, piano(n.replace('2', '4').replace('3', '4'), 1.0, .13), tt + b / 2)
    if i % 4 == 0: add(mus, pad([n.replace('2', '3') for n in ch], b * 4.2, .2, .4, 2400, .16), tt)
for i in range(5): add(sfx, ding(1760 if i % 2 else 1568, .2), 21.0 + i * .55)
add(sfx, bell(.22), 24.35)
chat = bp(rng.standard_normal(at(4.2)), 300, 2400) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * T[:at(4.2)]) * np.sin(2 * np.pi * 1.3 * T[:at(4.2)]))) * .05
add(sfx, chat * env(len(chat), .5, .6), 26.2)
add(sfx, riser(1.0, .18), 29.25); mus[at(30.1):at(30.25)] *= np.linspace(1, 0, at(30.25) - at(30.1))
# 5) end card: impact and a warm C major chord
add(sfx, boom(.75), 30.25)
for n, v in [('C3', .4), ('E3', .3), ('G3', .3), ('C4', .32), ('E4', .26), ('G4', .22)]: add(mus, piano(n, 4.5, v), 30.25)
add(mus, pad(['C3', 'E3', 'G3', 'C4'], 4.5, .5, 2.0, 2200, .22), 30.25)
for tt, n in [(31.9, 'G4'), (32.5, 'C5'), (33.2, 'E5')]: add(mus, piano(n, 2.5, .16), tt)
mus = verb(mus, .3); sfx = verb(sfx, .12)

# voice: phrases from the take, placed on the picture, with a narrator chain
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ.get('VO','raw/vo.mp3'), '-ac', '1', '-ar', str(SR), '-af',
    'highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=2.5,deesser=i=0.4,acompressor=threshold=-22dB:ratio=3:attack=5:release=140:makeup=3',
    '-f', 'f32le', '-'], capture_output=True).stdout
v = np.frombuffer(raw, np.float32).astype(float)
P = json.loads(os.environ['P']) if 'P' in os.environ else [(0.0, 2.25, .6), (2.28, 3.42, 2.9), (3.52, 6.36, 4.6), (6.37, 8.38, 11.2), (8.70, 9.95, 18.15), (10.2, 11.9, 20.7), (12.15, 13.35, 30.8), (13.68, 15.3, 32.1)]
vo = np.zeros(N)
for a, b2, t in P:
    seg = v[at(a):at(b2)].copy(); f = min(len(seg) // 4, at(.015)); seg[:f] *= np.linspace(0, 1, f); g = min(len(seg) // 3, at(.05)); seg[-g:] *= np.linspace(1, 0, g); add(vo, seg, t)
vo = vo + fftconvolve(vo, IR)[:N] * .06
act = np.convolve((np.abs(vo) > .02).astype(float), np.ones(at(.25)) / at(.25), 'same'); act = lp(np.clip(act * 4, 0, 1), 6, 1)
mix = mus * (1 - .5 * act) + sfx * (1 - .25 * act) + vo * 1.3
mix[-at(.6):] *= np.linspace(1, 0, at(.6)); mix /= np.max(np.abs(mix)) * 1.05
st = np.stack([mix, mix], 1); wide = lp(np.roll(mus * (1 - .5 * act), at(.011)), 8000) * .12; st[:, 0] += wide; st[:, 1] -= wide
st /= np.max(np.abs(st)) * 1.02; st.astype(np.float32).tofile(os.environ.get('OUT','mix.f32')); print('ok')
