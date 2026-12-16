"""Original sound effects, synthesized from scratch (no samples, no music)."""
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _phase(freq):
    return 2 * np.pi * np.cumsum(freq) / SR


def pop(freq=520, dur=0.13):
    t = _t(dur)
    f = freq * (1 + 1.3 * np.exp(-t * 45))
    env = np.exp(-t * 32) * (1 - np.exp(-t * 3000))
    s = np.sin(_phase(f)) * env
    click = rng.normal(0, 1, len(t)) * np.exp(-t * 900) * 0.25
    return (s + click) * 0.8


def tick(freq=1900, dur=0.06):
    t = _t(dur)
    env = np.exp(-t * 95)
    s = np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * freq * 1.47 * t)
    return s * env * 0.5


def whoosh(dur=0.45, rising=True):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    p = t / dur
    sweep = p if rising else 1 - p
    cutoff = 300 + 5200 * sweep ** 1.5
    a = np.exp(-2 * np.pi * cutoff / SR)
    lp = np.empty(n)
    y = 0.0
    for i in range(n):
        y = (1 - a[i]) * noise[i] + a[i] * y
        lp[i] = y
    hp = lp - np.convolve(lp, np.ones(40) / 40, mode="same")
    env = np.sin(np.pi * np.clip(p, 0, 1)) ** 2
    out = (0.6 * lp + 0.8 * hp) * env
    return out / (np.abs(out).max() + 1e-9) * 0.55


def ding(base=1046.5, dur=1.6):
    t = _t(dur)
    parts = [(1.0, 1.0, 2.6), (2.0, 0.45, 3.8), (2.76, 0.32, 5.5), (5.4, 0.16, 9.0)]
    s = sum(a * np.sin(2 * np.pi * base * r * t) * np.exp(-t * d) for r, a, d in parts)
    s *= 1 - np.exp(-t * 4000)
    return s / np.abs(s).max() * 0.6


def sparkle(dur=0.7, n=13, seed=3):
    r = np.random.default_rng(seed)
    out = np.zeros(int(dur * SR))
    for k in range(n):
        start = int(r.uniform(0, dur - 0.1) * SR)
        f = r.uniform(2600, 5200)
        t = _t(0.09)
        ping = np.sin(2 * np.pi * f * t) * np.exp(-t * 55) * (1 - k / n * 0.6)
        out[start:start + len(ping)] += ping
    return out / (np.abs(out).max() + 1e-9) * 0.35


def boing(dur=0.6):
    t = _t(dur)
    f = (170 + 160 * (1 - np.exp(-t * 6))) * (1 + 0.18 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 4))
    s = np.sin(_phase(f)) + 0.3 * np.sin(2 * _phase(f))
    return s * np.exp(-t * 4.5) * (1 - np.exp(-t * 2000)) * 0.55


def thump(dur=0.35):
    t = _t(dur)
    f = 55 + 110 * np.exp(-t * 25)
    s = np.sin(_phase(f)) * np.exp(-t * 11)
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 70) * 0.3
    return s * 0.9


def mix(events, total):
    """events: list of (time_s, mono_array, gain, pan[-1..1])."""
    n = int(total * SR) + 1
    L = np.zeros(n)
    R = np.zeros(n)
    for t0, snd, gain, pan in events:
        i = int(t0 * SR)
        if i >= n:
            continue
        seg = snd[: n - i] * gain
        L[i:i + len(seg)] += seg * np.sqrt((1 - pan) / 2)
        R[i:i + len(seg)] += seg * np.sqrt((1 + pan) / 2)
    st = np.stack([L, R], 1)
    st = np.tanh(st * 1.1)
    st = st / (np.abs(st).max() + 1e-9) * 0.89
    return (st * 32767).astype(np.int16)


# ---------- Pebble's own voice-like sounds (no words, synthesized chirps) ----------
def _voice(freq, dur, bright=0.35, vib=0.0, vibf=7.0):
    t = _t(dur)
    f = freq * (1 + vib * np.sin(2 * np.pi * vibf * t))
    ph = _phase(f)
    s = np.sin(ph) + bright * np.sin(2 * ph) + bright * 0.4 * np.sin(3 * ph)
    return s


def chirp(f0, f1, dur, bright=0.35, curve=0.6):
    t = _t(dur)
    p = (t / dur) ** curve
    f = f0 * (f1 / f0) ** p
    ph = _phase(f)
    s = np.sin(ph) + bright * np.sin(2 * ph) + bright * 0.4 * np.sin(3 * ph)
    env = (1 - np.exp(-t * 400)) * np.exp(-t * (2.5 / dur)) * np.clip((dur - t) / 0.02, 0, 1)
    return s * env


def _place(parts, total):
    out = np.zeros(int(total * SR))
    for t0, snd, g in parts:
        i = int(t0 * SR); seg = snd[: len(out) - i] * g
        out[i:i + len(seg)] += seg
    return out / (np.abs(out).max() + 1e-9)


def pebble_logo():
    """Pebble's signature 'bi-bi-bweee!' — the channel's sonic logo."""
    return _place([(0.00, chirp(880, 1250, 0.075), 0.8), (0.095, chirp(990, 1400, 0.075), 0.8),
                   (0.19, chirp(760, 1900, 0.30, curve=0.45), 1.0)], 0.52) * 0.6


def pebble_bip():
    return chirp(900, 1500, 0.09) / 1.6 * 0.6


def pebble_hmm():
    """Curious 'hmm?' — soft hum that rises at the end."""
    t = _t(0.6)
    f = 300 + 25 * np.sin(np.pi * t / 0.6) + 140 * np.clip((t - 0.38) / 0.22, 0, 1) ** 2
    f = f * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
    ph = _phase(f)
    s = np.sin(ph) + 0.25 * np.sin(2 * ph)
    env = np.sin(np.pi * np.clip(t / 0.6, 0, 1)) ** 0.7
    return s * env / 1.3 * 0.45


def pebble_gasp():
    """Quick rising 'ooh!' when Pebble spots the answer."""
    t = _t(0.22)
    f = 520 * (2.2 ** ((t / 0.22) ** 0.5))
    ph = _phase(f)
    s = np.sin(ph) + 0.3 * np.sin(2 * ph)
    breath = rng.normal(0, 1, len(t)) * 0.05
    env = (1 - np.exp(-t * 300)) * np.exp(-t * 6) * np.clip((0.22 - t) / 0.04, 0, 1)
    return (s + breath) * env / 1.4 * 0.55


def pebble_yay():
    """Happy 'bweee-ip!' at the reveal."""
    return _place([(0.0, chirp(700, 1500, 0.13), 0.9), (0.15, chirp(1150, 1900, 0.2, curve=0.4), 1.0)], 0.4) * 0.6


def pebble_giggle():
    """Bubbly giggle: a run of short falling chirps."""
    parts = [(i * 0.085, chirp(1500 - 80 * i, 1250 - 80 * i, 0.06), 1 - 0.08 * i) for i in range(5)]
    return _place(parts, 0.5) * 0.55


# ---------- Msto the fox: a soft, round puppy voice (no words) ----------
# Pebble is a tiny, high, glassy chirp. Msto is a fox cub: a warm little "voice" with a mouth that opens and closes
# (wa, oo, ee), two to three times lower than Pebble, with gentle starts and no harsh bark or growl.
CUB = 1.28        # a small head: every mouth resonance sits higher than in a grown-up animal
MOUTH = {v: tuple(CUB * x for x in f) for v, f in
         {"u": (340, 780, 2300), "o": (470, 880, 2450), "a": (760, 1250, 2650), "e": (430, 1950, 2700), "m": (270, 900, 2100)}.items()}


def _cub(f0, mouth, dur, env, breath=0.05, purr=0.0, soft=0.9, seed=5):
    """f0: pitch over time. mouth: [(moment 0..1, vowel)] the mouth moves through. env: loudness over time.
    soft: how quickly the overtones fade (higher = rounder and softer)."""
    t = _t(dur)
    f0 = np.broadcast_to(f0, t.shape)
    ph = _phase(f0)
    at = [m for m, _ in mouth]
    forms = [np.interp(t / dur, at, [MOUTH[v][i] for _, v in mouth]) for i in range(3)]
    s = np.zeros(len(t))
    for k in range(1, 13):
        fk = k * f0
        shape = sum(g / (1 + ((fk - F) / bw) ** 2) for F, bw, g in zip(forms, (190, 240, 380), (1.0, 0.8, 0.42)))
        s += np.where(fk < 5200, (shape + 0.12) / k ** soft, 0) * np.sin(k * ph)
    s /= np.abs(s).max() + 1e-9
    if purr:
        s *= 1 - purr * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t))
    if breath:
        n = np.random.default_rng(seed).normal(0, 1, len(t) + 24)
        n = np.convolve(n, np.ones(16) / 16, mode="same")[: len(t)]
        s = s + breath * n / (np.abs(n).max() + 1e-9)
    edge = np.clip(t / 0.018, 0, 1) * np.clip((dur - t) / 0.05, 0, 1)
    s = s * env * np.sin(0.5 * np.pi * edge)            # soft start and soft end, never a click
    return s / (np.abs(s).max() + 1e-9)


def _wa(top=560, dur=0.17, mouth=((0, "u"), (0.45, "a"), (1, "o")), seed=5):
    """One little 'wa!': the pitch hops up and settles, the mouth opens gently."""
    p = _t(dur) / dur
    f = top * (0.74 + 0.26 * np.sin(np.pi * np.clip(0.15 + p * 0.85, 0, 1)))
    return _cub(f, mouth, dur, np.exp(-p * 1.5), seed=seed)


def msto_yip():
    """A short cheerful 'wa!'"""
    return _wa(600, 0.17) * 0.8


def msto_bip():
    """A tiny soft 'woo'."""
    return _wa(470, 0.14, ((0, "u"), (0.5, "o"), (1, "u")), seed=9) * 0.72


def msto_logo():
    """Msto's signature: 'wa, wa, woo-ooo!', a baby howl that wobbles a little."""
    d = 0.52
    t = _t(d)
    p = t / d
    f = np.interp(p, [0, 0.3, 0.6, 1], [430, 640, 650, 540]) * (1 + 0.018 * np.sin(2 * np.pi * 6 * t) * np.clip(p * 3 - 1, 0, 1))
    howl = _cub(f, ((0, "u"), (0.3, "o"), (1, "u")), d, np.interp(p, [0, 0.15, 0.7, 1], [0.3, 1, 0.85, 0.1]))
    return _place([(0.0, _wa(520, 0.14), 0.8), (0.17, _wa(580, 0.14, seed=8), 0.85), (0.34, howl, 1.0)], 0.88) * 0.85


def msto_hmm():
    """A curious little 'oh-oh?': two soft hums, the second one rising."""
    def hum(f0, f1, d):
        p = _t(d) / d
        return _cub(f0 * (f1 / f0) ** p, ((0, "u"), (0.5, "o"), (1, "o")), d, np.sin(np.pi * np.clip(p, 0.02, 0.98)) ** 0.6, breath=0.03, purr=0.1)
    return _place([(0.0, hum(228, 214, 0.22), 0.85), (0.27, hum(236, 318, 0.30), 1.0)], 0.6) * 0.62


def msto_gasp():
    """A surprised 'ooh!'"""
    d = 0.26
    p = _t(d) / d
    return _cub(np.interp(p, [0, 0.6, 1], [390, 600, 640]), ((0, "u"), (0.6, "o"), (1, "a")), d, np.interp(p, [0, 0.25, 1], [0.4, 1, 0.4]), breath=0.16) * 0.78


def msto_yay():
    """Happy 'wa-wa-weee!'"""
    d = 0.36
    t = _t(d)
    p = t / d
    f = np.interp(p, [0, 0.4, 1], [500, 720, 660]) * (1 + 0.015 * np.sin(2 * np.pi * 7 * t))
    wee = _cub(f, ((0, "u"), (0.35, "a"), (1, "e")), d, np.interp(p, [0, 0.15, 0.7, 1], [0.3, 1, 0.8, 0.1]))
    return _place([(0.0, _wa(540, 0.14), 0.8), (0.16, _wa(600, 0.14, seed=8), 0.85), (0.32, wee, 1.0)], 0.7) * 0.85


def msto_giggle():
    """A baby laugh: 'heh-heh-hee-hee', soft and bouncy."""
    parts = []
    for i, top in enumerate((520, 560, 600, 560)):
        d = 0.11
        p = _t(d) / d
        parts.append((i * 0.135, _cub(top * (1.06 - 0.16 * p), ((0, "a"), (1, "e")), d, np.sin(np.pi * np.clip(p, 0.03, 0.97)) ** 0.7,
                                      breath=0.2, seed=20 + i), 1 - 0.08 * i))
    return _place(parts, 0.56) * 0.78


# ---------- taking turns ----------
def take_turns(events, length, gap=0.05, late=1.3):
    """Pebble and Msto never talk over each other: the one who comes second waits until the first has finished.
    A sound that would come more than `late` seconds too late is left out. events: (time, name, gain, pan)."""
    out, free = [], {"pebble": 0.0, "msto": 0.0}        # when each one's last sound ends
    for t, name, gain, pan in sorted(events, key=lambda e: e[0]):
        who = name.split("_")[0]
        if who not in free:
            out.append((t, name, gain, pan)); continue
        other = "msto" if who == "pebble" else "pebble"
        start = max(t, free[other] + gap if free[other] > 0 else 0)
        if start - t > late:
            continue
        free[who] = max(free[who], start + length[name])
        out.append((start, name, gain, pan))
    return out
