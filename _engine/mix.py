#!/usr/bin/env python3
"""Mistura do story: voz (audio/vo) + SFX de carro sintetizados + cama de musica drift/phonk sintetizada (original).
Uso: mix.py <pasta>   (default tokyo-drift)
Troca de musica: MUSIC_FILE=/caminho/faixa.(wav|mp3) mix.py  -> usa essa faixa (so com licenca) em vez da cama sintetizada."""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).parent))
from sfx import put, tick, whoosh, boom  # noqa
from scipy.signal import butter, sosfilt, lfilter

SR = 48000
HERE = Path(__file__).resolve().parent
R = HERE.parent / (sys.argv[1] if len(sys.argv) > 1 else "tokyo-drift")
T = json.loads((R / "timeline.json").read_text()); EV = json.loads((R / "audio/events.json").read_text())
n = int((T["total"] + 0.05) * SR)
rng = np.random.default_rng(365)


def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR


# ---------------------------------------------------------------- SFX de carro
def rev(d=2.6):
    t = tt(d); f = 62 + 190 * (t / d) ** 1.6                      # rotacao a subir
    ph = np.cumsum(f) / SR * 2 * np.pi
    x = sum((1 / k) * np.sin(k * ph + k) for k in range(1, 9))     # harmonicas = motor V8
    x = x * (0.7 + 0.3 * np.sin(2 * np.pi * (f / 2) * t))          # batida dos cilindros
    cut = 500 + 3500 * (t / d); y = np.zeros_like(x); k = 1024
    for a in range(0, len(x), k): y[a:a + k] = lp(x[a:a + k], min(cut[a], 9000), 1)
    env = np.minimum(1, t / .08) * np.minimum(1, (d - t) / .25)
    lim = 0.5 + 0.5 * (np.sin(2 * np.pi * 14 * t) > 0) * (t > d - .5)  # corta-gas final
    return np.tanh(1.6 * y / (np.abs(y).max() + 1e-9)) * env * lim


def screech(d=1.0):
    t = tt(d); nz = rng.standard_normal(len(t)); c = 2600 + 700 * np.sin(2 * np.pi * 1.7 * t) + 500 * t
    x = np.zeros_like(nz); k = 512
    for a in range(0, len(nz), k):
        f = c[a]; x[a:a + k] = bp(nz[a:a + k], f * .8, f * 1.25, 2)
    x *= (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t)) * np.minimum(1, t / .04) * np.exp(-t * 2.2)
    return x / (np.abs(x).max() + 1e-9)


def bov(d=.7):
    t = tt(d); x = hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 7) * np.minimum(1, t / .01)
    x += .5 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 25)
    return x / (np.abs(x).max() + 1e-9)


def gear(d=.25):
    t = tt(d); x = rng.standard_normal(len(t)) * np.exp(-t * 220) + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 28)
    x += .6 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 300)
    return np.tanh(2 * x) / 1.2


def hit(d=1.1):
    b = boom(rng, d, SR); t = tt(d)
    return np.tanh(b + .5 * bp(rng.standard_normal(len(t)), 800, 6000) * np.exp(-t * 14))


def ding(d=1.2):
    t = tt(d); return (np.sin(2 * np.pi * 1568 * t) + .5 * np.sin(2 * np.pi * 2349 * t) + .25 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 4.5) * .6


def bell(d=1.6):
    t = tt(d); f = 1318.5
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in ((1, 1, 2.6), (2.0, .45, 3.4), (2.76, .35, 4.2), (5.4, .15, 6))) * .5 * np.minimum(1, t / .002)


def sparkle(d=1.3):
    x = np.zeros(int(d * SR)); r = np.random.default_rng(7)
    for k in range(14):
        a = int(r.uniform(0, .9) * SR); f = r.choice([2093, 2637, 3136, 3951]); tt_ = tt(.25)
        y = np.sin(2 * np.pi * f * tt_) * np.exp(-tt_ * 16) * r.uniform(.3, 1); x[a:a + len(y)] += y[:len(x) - a]
    return x * .6


def firework(d=1.6):
    t = tt(d); w = int(.4 * SR); f = 500 + 2200 * (t[:w] / .4) ** 2
    y = np.zeros(len(t)); y[:w] = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 * np.minimum(1, (t[:w]) / .02)
    a = w; b = boom(rng, 1.0, SR)[:len(t) - a] * .8; y[a:a + len(b)] += b
    r = np.random.default_rng(3); cr = np.zeros(len(t))
    for k in range(40):
        p = a + int(r.uniform(.05, 1.1) * SR)
        if p + 400 < len(t): cr[p:p + 400] += r.standard_normal(400) * np.exp(-np.arange(400) / 60) * r.uniform(.2, .6)
    return np.tanh(y + hp(cr, 2500)) * .9


K = {"bell": bell, "sparkle": sparkle, "firework": firework, "rev": rev, "screech": screech, "bov": bov, "gear": gear, "hit": hit, "ding": ding,
     "whoosh": lambda: whoosh(rng, .38, SR, 250, 5000), "tick": lambda: tick(SR)}
fx = np.zeros((n, 2))
for e in EV:
    put(fx, K[e["kind"]](), max(0.0, e["t"]), SR, g=e["g"])

# ---------------------------------------------------------------- voz
vo = np.zeros((n, 2)); nv = 0
for p in T["planos"]:
    for ln in p["lines"]:
        w = R / "audio/vo" / f'{ln["id"]}.wav'
        if w.exists():
            x, _ = sf.read(w, dtype="float64"); put(vo, x if x.ndim == 1 else x.mean(axis=1), ln["abs"], SR); nv += 1


# ---------------------------------------------------------------- musica original (drift trap / phonk, 140 BPM, A hirajoshi)
def synth_bed(total):
    bpm = 140.0; step = 60 / bpm / 4                      # semicolcheia
    nstep = int(total / step) + 32; buf = np.zeros(int((nstep * step + 3) * SR))
    def add(x, t, g=1.0): a = int(t * SR); buf[a:a + len(x)] += x[:max(0, len(buf) - a)] * g
    def kick():
        t = tt(.45); f = 45 + 120 * np.exp(-t * 28); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7))
    def clap():
        t = tt(.3); x = bp(rng.standard_normal(len(t)), 1100, 3800) * np.exp(-t * 20); return x * 1.4 + .3 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
    def hat(o=False):
        t = tt(.22 if o else .06); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * (16 if o else 60)) * .45
    def cow(f=830):
        t = tt(.28); x = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.504 * t)); return bp(x, 500, 2600) * np.exp(-t * 14) * .5
    def b808(f0, d=.7):
        t = tt(d); f = f0 * (1 + .5 * np.exp(-t * 30)); return np.tanh(2.4 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 3.2) * np.minimum(1, t / .004)
    def pluck(f, d=.7):
        N = int(SR / f); a = np.zeros(N + 2); a[0] = 1; a[N] = -.5 * .996; a[N + 1] = -.5 * .996
        x = lfilter([1.0], a, np.concatenate([rng.uniform(-1, 1, N), np.zeros(int(d * SR))])) [:int(d * SR)]
        return x / (np.abs(x).max() + 1e-9) * np.exp(-tt(d) * 3.0)
    A = 55.0; hira = {"A": 1.0, "B": 9 / 8, "C": 6 / 5, "E": 3 / 2, "F": 8 / 5}  # A B C E F (hirajoshi)
    bass = [("A", 0), ("A", 6), ("C", 10), ("A", 14)]
    lead = {0: "E", 3: "F", 6: "E", 8: "C", 11: "B", 14: "A"}                     # frase de 1 compasso
    lead2 = {0: "A", 2: "C", 4: "E", 6: "F", 8: "E", 10: "C", 12: "B", 14: "A"}
    for s in range(nstep):
        t0 = s * step; sb = s % 16; bar = (s // 16) % 4
        if sb in (0, 6, 10) or (bar == 3 and sb == 14): add(kick(), t0, .95)
        if sb in (4, 12): add(clap(), t0, .7)
        add(hat(sb % 4 == 2), t0, .6 if sb % 2 == 0 else .35)
        if bar % 2 == 1 and sb in (13, 14, 15): add(hat(), t0 + step / 2, .4)       # roll de fim de compasso
        if sb in (2, 6, 10, 14): add(cow(830 if sb % 8 == 2 else 1110), t0, .7)
        for nm, p in bass:
            if sb == p: add(b808(A * hira[nm] * (1 if bar < 3 else .5 * 4 / 4), .7), t0, .9)
        ph = lead if bar % 2 == 0 else lead2
        if sb in ph: add(pluck(440 * hira[ph[sb]] * (2 if bar == 3 else 1), .9), t0, .55)
    t = tt(len(buf) / SR); pad = (np.sin(2 * np.pi * 110 * t) + .6 * np.sin(2 * np.pi * 164.8 * t)) * (0.5 + .5 * np.sin(2 * np.pi * .12 * t)) * .08
    buf += lp(pad, 700, 1)
    b = np.repeat(buf[:, None], 2, 1); b[:, 1] = np.roll(b[:, 0], int(.007 * SR)) * .98    # leve alargamento estereo
    return b


MID = lambda m: 440 * 2 ** ((m - 69) / 12)
SONGS = {  # (bpm, beats_por_compasso, melodia [(midi, beats)], acordes por compasso (midi raiz))
    "jingle": (120, 4, [(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(76,1),(74,1),(74,1),(76,1),(74,2),(79,2)],
               [48, 48, 48, 48, 53, 53, 48, 48, 55, 55, 48, 48]),
    "merry": (126, 3, [(74,1),(79,1),(79,.5),(81,.5),(79,.5),(78,.5),(76,1),(76,1),(76,1),(81,1),(81,.5),(83,.5),(81,.5),(79,.5),(78,1),(74,1),(74,1),(83,1),(83,.5),(84,.5),(83,.5),(81,.5),(79,1),(76,1),(74,.5),(74,.5),(76,1),(81,1),(78,1),(79,3)],
              [43, 43, 40, 45, 38, 47, 43, 40, 45, 38, 43, 43]),
    "auld": (92, 4, [(74,1),(79,1.5),(79,.5),(79,1),(83,1),(81,1.5),(79,.5),(81,1),(83,1),(79,1.5),(79,.5),(83,1),(86,1),(88,3),(88,1),(88,1.5),(86,.5),(83,1),(83,1),(79,1.5),(79,.5),(81,1),(79,1),(79,1.5),(76,.5),(76,1),(74,1),(79,4)],
             [43, 43, 38, 43, 43, 38, 40, 43, 43, 38, 43, 43]),
}


def synth_song(name, total):
    bpm, bar, mel, chords = SONGS[name]; sb = 60 / bpm
    buf = np.zeros(int((total + 6) * SR)); nm = 0
    def add(x, t, g=1.0):
        a = int(t * SR)
        if a < len(buf): buf[a:a + len(x)] += x[:len(buf) - a] * g
    def tone(f, d, dec): t = tt(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * dec)
    def bellt(f, d=1.4): t = tt(d); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in ((1, 1, 2.8), (2.0, .4, 4), (2.76, .25, 5), (5.4, .1, 8))) * np.minimum(1, t / .003)
    def kick(): t = tt(.4); return np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 7) * 1.1
    def shaker(): t = tt(.08); return hp(rng.standard_normal(len(t)), 6500) * np.exp(-t * 45) * .35
    t0 = 0.0; blen = sum(b for _, b in mel); loop = blen * sb; k = 0
    while t0 < total + 2:
        t = t0
        for m, b in mel:
            add(bellt(MID(m)), t, .55); add(tone(MID(m - 12), .9, 5), t, .16); t += b * sb
        for ib in range(int(blen / bar)):
            root = chords[(ib + 0) % len(chords)]; tb = t0 + ib * bar * sb
            for iv, g in ((0, .16), (7, .12), (12, .1), (16 if name != "merry" else 15, .1)):
                pass
            pad = sum(tone(MID(root + iv), bar * sb, .6) * g for iv, g in ((12, .09), (19, .07), (24, .06), ((28 if name != "merry" else 27), .05)))
            add(pad, tb, 1.0); add(tone(MID(root - 12), bar * sb * .9, 1.6), tb, .28)
        nb = int(blen)
        for ib in range(nb):
            tb = t0 + ib * sb
            if name == "auld":
                if ib % 2 == 0: add(kick(), tb, .5)
                add(shaker(), tb + sb / 2, .7)
            else:
                add(shaker(), tb, .8); add(shaker(), tb + sb / 2, .5)
        t0 += loop
    return np.repeat(buf[:int(total * SR) + 3 * SR, None], 2, 1)


mf = os.environ.get("MUSIC_FILE")
style = (R / "style.txt").read_text().strip() if (R / "style.txt").exists() else "drift"
if mf and Path(mf).exists():
    b, sr = sf.read(mf, dtype="float64", always_2d=True)
    if sr != SR:
        from scipy.signal import resample_poly; b = resample_poly(b, SR, sr, axis=0)
    if b.shape[1] == 1: b = np.repeat(b, 2, 1)
    src = "ficheiro " + Path(mf).name
elif style in SONGS:
    (HERE / "beds").mkdir(exist_ok=True); bp_ = HERE / "beds" / f"{style}.wav"
    if not bp_.exists(): sf.write(bp_, synth_song(style, 40), SR, subtype="PCM_16")
    b, _ = sf.read(bp_, dtype="float64", always_2d=True); src = "cama festiva " + style
else:
    bed_path = R / "musica/bed-drift.wav"
    if not bed_path.exists():
        b = synth_bed(max(T["total"], 12) + 1); sf.write(bed_path, b, SR, subtype="PCM_16")
    b, _ = sf.read(bed_path, dtype="float64", always_2d=True)
    src = "cama sintetizada (original)"
b = b[:n]; bed = np.zeros((n, 2)); bed[:len(b)] = b
bed /= max(1e-9, np.sqrt(np.mean(bed ** 2))); bed *= 10 ** (-15 / 20)
if nv:
    env = np.convolve(np.abs(vo.mean(axis=1)), np.ones(int(.05 * SR)) / int(.05 * SR), mode="same") > .004
    g = np.where(env, 10 ** (-12 / 20), 1.0); k = int(.15 * SR)
    g = np.convolve(np.pad(g, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid"); bed *= g[:, None]
fo = int(1.1 * SR); bed[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2; fi = int(.04 * SR); bed[:fi] *= np.linspace(0, 1, fi)[:, None]
(R / "work").mkdir(exist_ok=True)
sf.write(R / "work/mix-raw.wav", np.clip(vo * 1.5 + fx * .8 + bed, -1, 1), SR, subtype="PCM_24")
print("ok", T["total"], "s |", "voz" if nv else "sem voz", "|", src)
