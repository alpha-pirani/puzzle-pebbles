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


# ---------- Msto the fox: a warmer, lower, yippy voice (no words) ----------
def _fox_voice(f, dur, harm=(1.0, 0.55, 0.4, 0.25, 0.15), env_k=None, breath=0.0):
    t = _t(dur)
    ph = _phase(f)
    s = sum(a * np.sin((i + 1) * ph) for i, a in enumerate(harm))
    if breath:
        s = s + rng.normal(0, 1, len(t)) * breath
    k = env_k if env_k is not None else 4.0 / dur
    env = (1 - np.exp(-t * 500)) * np.exp(-t * k) * np.clip((dur - t) / 0.02, 0, 1)
    return s * env


def _yip(f0, f1, dur=0.13):
    t = _t(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    return _fox_voice(f, dur, breath=0.04) / 2.2


def msto_yip():
    """A sharp little 'yip!'"""
    return _yip(950, 560, 0.13) * 0.8


def msto_bip():
    """Small friendly 'yap'."""
    return _yip(640, 520, 0.09) * 0.55


def msto_logo():
    """Msto's signature: 'yip-yip-yoooo!' ending in a tiny happy howl."""
    t = _t(0.42)
    f = 520 + 520 * np.clip((t - 0.0) / 0.2, 0, 1) ** 0.5 - 140 * np.clip((t - 0.2) / 0.22, 0, 1)
    f = f * (1 + 0.025 * np.sin(2 * np.pi * 7 * t))
    howl = _fox_voice(f, 0.42, harm=(1.0, 0.4, 0.2), env_k=3.0) / 1.6
    return _place([(0.0, _yip(900, 650, 0.09), 0.9), (0.11, _yip(1000, 700, 0.09), 0.9), (0.24, howl, 0.9)], 0.7) * 0.65


def msto_hmm():
    """Curious low 'hmmm?' with a nasal edge."""
    t = _t(0.6)
    f = 210 + 20 * np.sin(np.pi * t / 0.6) + 120 * np.clip((t - 0.4) / 0.2, 0, 1) ** 2
    ph = _phase(f * (1 + 0.015 * np.sin(2 * np.pi * 5 * t)))
    s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph)
    env = np.sin(np.pi * np.clip(t / 0.6, 0, 1)) ** 0.7
    return s * env / 1.8 * 0.5


def msto_gasp():
    """Quick surprised 'huh!'"""
    t = _t(0.2)
    f = 330 * (2.0 ** ((t / 0.2) ** 0.5))
    s = _fox_voice(f, 0.2, harm=(1.0, 0.5, 0.3), env_k=7.0, breath=0.06)
    return s / 1.8 * 0.6


def msto_yay():
    """Happy 'yip-yip-yaaay!'"""
    t = _t(0.3)
    f = 600 + 700 * (t / 0.3) ** 0.7
    f = f * (1 + 0.02 * np.sin(2 * np.pi * 8 * t))
    yay = _fox_voice(f, 0.3, harm=(1.0, 0.45, 0.25), env_k=3.0) / 1.7
    return _place([(0.0, _yip(850, 600, 0.1), 0.8), (0.12, _yip(950, 650, 0.1), 0.8), (0.26, yay, 1.0)], 0.6) * 0.65


def msto_giggle():
    """Chuckle: 'heh-heh-heh-heh' short pulses."""
    parts = []
    for i in range(4):
        t = _t(0.07)
        f = 560 - 30 * i + 40 * (t / 0.07)
        parts.append((i * 0.11, _fox_voice(f, 0.07, harm=(1.0, 0.5, 0.3), env_k=20.0, breath=0.05) / 2.0, 1 - 0.1 * i))
    return _place(parts, 0.5) * 0.5
