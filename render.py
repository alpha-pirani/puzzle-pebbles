"""Puzzle Pebbles — Find the Odd One Out Shorts (3 levels). 1080x1920, 30 fps.
The levels come from episode.py, so every episode is a new puzzle."""
import math, os, subprocess, sys, random
import cairocffi as cairo
import items
from pebble_v4 import get as _get_pebble
_PB = _get_pebble()
pebble2 = _PB.draw
hand = _PB.hand

W, H, FPS = 1080, 1920, 30
FONT = "Fredoka Light"
NAVY = (0.13, 0.19, 0.24)
WHITE = (1, 1, 1)
GREEN = (0.13, 0.77, 0.37)

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def out_back(p, s=1.9):
    p = clamp(p) - 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2

def in_back(p, s=1.7):
    p = clamp(p)
    return (s + 1) * p ** 3 - s * p ** 2

def out_cubic(p):
    p = clamp(p) - 1
    return p ** 3 + 1

def in_out(p):
    p = clamp(p)
    return 3 * p * p - 2 * p ** 3

def popk(t, t0, dur=0.35):
    if t < t0:
        return 0.0
    return out_back((t - t0) / dur)

def hexc(h, a=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)

# ---------- primitives ----------
def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()

def ellipse(cr, cx, cy, rx, ry):
    cr.save(); cr.translate(cx, cy); cr.scale(rx, ry)
    cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

def text(cr, s, x, y, size, fill=NAVY, outline=None, ow=0, scale=1.0, rot=0.0, alpha=1.0, anchor="c"):
    if scale <= 0.001 or alpha <= 0.001:
        return
    cr.save()
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    xb, yb, tw, th, _, _ = cr.text_extents(s)
    cr.translate(x, y); cr.rotate(rot); cr.scale(scale, scale)
    dx = -xb - tw / 2 if anchor == "c" else -xb
    dy = -yb - th / 2
    cr.move_to(dx, dy); cr.text_path(s)
    if outline:
        cr.set_source_rgba(*outline, alpha); cr.set_line_width(ow)
        cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*fill, alpha); cr.fill()
    cr.restore()

# ---------- background ----------
_bg = None
def background(cr, t):
    global _bg
    if _bg is None:
        _bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(_bg)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *hexc("#BFE6FF")); g.add_color_stop_rgb(1, *hexc("#FFF3D6"))
        c.set_source(g); c.paint()
        # faint polka dots
        c.set_source_rgba(1, 1, 1, 0.35)
        for yy in range(0, H + 80, 80):
            for xx in range(0, W + 80, 80):
                c.arc(xx + (40 if (yy // 80) % 2 else 0), yy, 7, 0, 2 * math.pi); c.fill()
    cr.set_source_surface(_bg); cr.paint()
    r = random.Random(11)
    for i in range(12):
        bx = r.uniform(0, W); sp = r.uniform(25, 60); rad = r.uniform(18, 60)
        by = (r.uniform(0, H) - t * sp) % (H + 200) - 100
        bx += 20 * math.sin(t * 0.8 + i)
        cr.set_source_rgba(1, 1, 1, 0.28); cr.arc(bx, by, rad, 0, 2 * math.pi); cr.fill()

# ---------- Pebble the mascot ----------
def pebble(cr, x, y, s=1.0, look=(0, 0), mouth="smile", t=0.0, squash=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s * (1 + squash * 0.12), s * (1 - squash * 0.12))
    # sprout
    cr.set_source_rgb(*hexc("#2FA84F")); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    sway = 0.12 * math.sin(t * 3)
    cr.save(); cr.translate(0, -72); cr.rotate(sway)
    cr.move_to(0, 0); cr.line_to(0, -26); cr.stroke()
    for side in (-1, 1):
        cr.save(); cr.translate(0, -26); cr.rotate(side * 0.6); cr.scale(side, 1)
        cr.move_to(0, 0); cr.curve_to(10, -18, 34, -16, 38, -4); cr.curve_to(28, 8, 8, 6, 0, 0)
        cr.set_source_rgb(*hexc("#4CD964")); cr.fill_preserve()
        cr.set_source_rgb(*hexc("#2FA84F")); cr.set_line_width(4); cr.stroke(); cr.restore()
    cr.restore()
    # feet
    cr.set_source_rgb(*hexc("#1E8F82"))
    for fx in (-42, 42):
        ellipse(cr, fx, 70, 26, 14); cr.fill()
    # body
    cr.move_to(-88, 10)
    cr.curve_to(-92, -60, -40, -80, 0, -80)
    cr.curve_to(48, -80, 94, -58, 90, 8)
    cr.curve_to(88, 62, 46, 78, 0, 78)
    cr.curve_to(-50, 78, -86, 60, -88, 10); cr.close_path()
    g = cairo.LinearGradient(0, -80, 0, 80)
    g.add_color_stop_rgb(0, *hexc("#5EE0CF")); g.add_color_stop_rgb(1, *hexc("#2BB3A2"))
    cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgb(*hexc("#1E8F82")); cr.set_line_width(6); cr.stroke()
    # belly shine
    cr.set_source_rgba(1, 1, 1, 0.28); ellipse(cr, -38, -46, 22, 12); cr.fill()
    # eyes
    blink = 1.0
    ph = (t % 3.7)
    if ph < 0.13:
        blink = 0.12
    lx, ly = look
    for ex in (-34, 34):
        cr.set_source_rgb(1, 1, 1); ellipse(cr, ex, -16, 25, 28 * blink); cr.fill()
        cr.set_source_rgb(*hexc("#1E8F82")); cr.set_line_width(4); ellipse(cr, ex, -16, 25, 28 * blink); cr.stroke()
        if blink > 0.5:
            cr.set_source_rgb(*NAVY); ellipse(cr, ex + lx * 9, -14 + ly * 10, 12, 13); cr.fill()
            cr.set_source_rgb(1, 1, 1); ellipse(cr, ex + lx * 9 + 4, -19 + ly * 10, 4, 4); cr.fill()
    # cheeks
    cr.set_source_rgba(*hexc("#FF7AA8"), 0.55)
    for cx in (-60, 60):
        ellipse(cr, cx, 20, 13, 8); cr.fill()
    # mouth
    cr.set_source_rgb(*NAVY); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if mouth == "smile":
        cr.arc(0, 18, 18, 0.25 * math.pi, 0.75 * math.pi); cr.stroke()
    else:  # cheer: open D mouth
        cr.move_to(-22, 18); cr.curve_to(-20, 52, 20, 52, 22, 18); cr.close_path()
        cr.set_source_rgb(*hexc("#7A1F3D")); cr.fill_preserve()
        cr.set_source_rgb(*NAVY); cr.set_line_width(5); cr.stroke()
        cr.set_source_rgb(*hexc("#FF7AA8")); ellipse(cr, 0, 38, 10, 6); cr.fill()
    cr.restore()

# ---------- puzzle items ----------
def balloon(cr, cx, cy, s, color):
    cr.save(); cr.translate(cx, cy)
    cr.set_source_rgb(*hexc("#8A9BAE")); cr.set_line_width(3)
    cr.move_to(0, 0.30 * s); cr.curve_to(-0.08 * s, 0.38 * s, 0.08 * s, 0.44 * s, 0, 0.52 * s); cr.stroke()
    cr.set_source_rgb(*color)
    cr.move_to(0, 0.24 * s); cr.line_to(-0.05 * s, 0.31 * s); cr.line_to(0.05 * s, 0.31 * s); cr.close_path(); cr.fill()
    ellipse(cr, 0, -0.06 * s, 0.27 * s, 0.32 * s); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(3); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.55); ellipse(cr, -0.1 * s, -0.17 * s, 0.06 * s, 0.1 * s); cr.fill()
    cr.restore()

def fish(cr, cx, cy, s, facing=1):
    cr.save(); cr.translate(cx, cy); cr.scale(facing, 1)
    cr.set_source_rgb(*hexc("#FFB020"))
    cr.move_to(-0.22 * s, 0); cr.line_to(-0.44 * s, -0.18 * s); cr.line_to(-0.40 * s, 0); cr.line_to(-0.44 * s, 0.18 * s); cr.close_path(); cr.fill()
    cr.move_to(-0.05 * s, -0.18 * s); cr.curve_to(0, -0.34 * s, 0.12 * s, -0.30 * s, 0.14 * s, -0.17 * s); cr.fill()
    cr.set_source_rgb(*hexc("#3D9BFF")); ellipse(cr, 0.02 * s, 0, 0.3 * s, 0.2 * s); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(3); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(0.035 * s)
    for sx in (-0.08, 0.02):
        cr.move_to(sx * s, -0.16 * s); cr.curve_to((sx + 0.04) * s, -0.05 * s, (sx + 0.04) * s, 0.05 * s, sx * s, 0.16 * s); cr.stroke()
    cr.set_source_rgb(1, 1, 1); cr.arc(0.19 * s, -0.05 * s, 0.065 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*NAVY); cr.arc(0.205 * s, -0.045 * s, 0.035 * s, 0, 2 * math.pi); cr.fill()
    cr.restore()

def star(cr, cx, cy, s, points=5, sleepy=False):
    cr.save(); cr.translate(cx, cy)
    R, r = 0.4 * s, 0.4 * s * (0.48 if points == 5 else 0.56)
    for k in range(points * 2):
        a = -math.pi / 2 + k * math.pi / points
        rad = R if k % 2 == 0 else r
        (cr.move_to if k == 0 else cr.line_to)(rad * math.cos(a), rad * math.sin(a))
    cr.close_path()
    cr.set_source_rgb(*hexc("#FFCC33")); cr.fill_preserve()
    cr.set_source_rgb(*hexc("#F08A00")); cr.set_line_width(0.035 * s); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    cr.set_source_rgb(*NAVY); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if sleepy:
        cr.set_line_width(0.03 * s)
        for ex in (-0.085, 0.085):
            cr.arc(ex * s, -0.02 * s, 0.04 * s, 0.15 * math.pi, 0.85 * math.pi); cr.stroke()
    else:
        for ex in (-0.085, 0.085):
            cr.arc(ex * s, -0.01 * s, 0.038 * s, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(0.03 * s); cr.arc(0, 0.05 * s, 0.07 * s, 0.2 * math.pi, 0.8 * math.pi); cr.stroke()
    cr.restore()

# ---------- confetti ----------
PALETTE = [hexc(c) for c in ("#FF4D5E", "#FFB020", "#3D9BFF", "#4CD964", "#B36BFF", "#FF7AA8")]
def confetti(cr, t, t0, x0, y0, n=46, seed=1, spread=700):
    if t < t0:
        return
    dt = t - t0
    if dt > 1.6:
        return
    r = random.Random(seed)
    for i in range(n):
        vx = r.uniform(-spread, spread); vy = r.uniform(-1300, -450)
        w = r.uniform(14, 24); h = r.uniform(8, 12); rs = r.uniform(-9, 9)
        col = r.choice(PALETTE)
        x = x0 + vx * dt; y = y0 + vy * dt + 0.5 * 2300 * dt * dt
        a = clamp(1 - dt / 1.6)
        cr.save(); cr.translate(x, y); cr.rotate(rs * dt)
        cr.set_source_rgba(*col, a); cr.rectangle(-w / 2, -h / 2, w, h); cr.fill(); cr.restore()

# ---------- layout ----------
CARD = (100, 470, 880, 880)  # x, y, w, h
EVENTS = []  # (abs_time, sound_name, gain, pan)

def sfx(at, name, gain=1.0, pan=0.0):
    EVENTS.append((at, name, gain, pan))

LEVELS = [
    dict(n=3, kind="balloon", odd_type="color", odd=5, T=5, label="LEVEL 1", diff="EASY", col="#22C55E"),
    dict(n=4, kind="fish", odd_type="flip", odd=9, T=6, label="LEVEL 2", diff="MEDIUM", col="#FF9F1C"),
    dict(n=5, kind="star", odd_type="sleepy", odd=17, T=7, label="LEVEL 3", diff="HARD", col="#FF4D6D"),
]

def level_len(L):
    return 1.2 + L["T"] + 2.3 + 0.45

def cell_center(L, idx):
    n = L["n"]; x, y, w, h = CARD
    pad = 60; area = w - 2 * pad; cs = area / n
    r, c = divmod(idx, n)
    return x + pad + cs * (c + 0.5), y + pad + cs * (r + 0.5), cs

def draw_item(cr, L, idx, cx, cy, s):
    variant = L["odd_type"] if idx == L["odd"] else "base"
    cr.save(); cr.translate(cx, cy)
    items.draw(L["kind"], cr, s, variant)
    cr.restore()

def set_levels(levels):
    """Swap in a new episode's three levels (see episode.py)."""
    LEVELS[:] = levels

DRAW_BG = True  # the long landscape video draws its own background

SLIDE = 1150  # how far the card slides in and out (the landscape video needs more)

def card_offset(t, t_out):
    if t < t_out:
        return (1 - out_back(t / 0.5, 1.4)) * SLIDE
    return -in_back((t - t_out) / 0.45) * SLIDE

def draw_header(cr, L, t, t_out, start, register):
    hk = popk(t, 0.15) * (1 - in_back((t - t_out) / 0.45) if t > t_out else 1)
    if register:
        sfx(start + 0.15, "pop", 0.8, -0.2)
    if hk > 0:
        cr.save(); cr.translate(540, 200); cr.scale(hk, hk)
        rrect(cr, -330, -55, 380, 110, 55); cr.set_source_rgb(*hexc(L["col"])); cr.fill()
        text(cr, L["label"], -140, 0, 66 if len(L["label"]) <= 7 else 58, WHITE)
        rrect(cr, 70, -55, 260, 110, 55); cr.set_source_rgb(*WHITE); cr.fill()
        text(cr, L["diff"], 200, 0, 56, hexc(L["col"]))
        cr.restore()

def draw_peek(cr, t, start, t_reveal, target, register):
    """Pebble peeking over the card: idle, searching with the lens, then cheering at the answer."""
    PX, PY, PS = 900, 426, 1.0
    found = t >= t_reveal
    jump = 0.0
    if found:
        jt = t - t_reveal - 0.3
        jump = max(0.0, 4 * 80 * (jt / 0.5) * (1 - jt / 0.5)) if 0 < jt < 0.5 else 0.0
    peek = out_back((t - 0.35) / 0.5) if t > 0.35 else 0
    if found:
        dx, dy = target[0] - PX, target[1] - PY
        d = math.hypot(dx, dy) or 1
        look = (dx / d, dy / d)
    else:
        look = (-0.6 + 0.5 * math.sin(t * 1.6), 0.5 + 0.4 * math.sin(t * 1.1))
    if not found:
        lens = out_cubic((t - 1.0) / 0.35) if t > 1.0 else 0.0
        mood = "search" if t > 1.1 else "idle"
    else:
        lens = 1 - out_cubic((t - t_reveal) / 0.15)
        mood = "surprise" if t - t_reveal < 0.3 else "cheer"
    cheering = found and t - t_reveal >= 0.3
    pebble2(cr, PX, PY + (1 - peek) * 170 - jump, PS, start + t, mood, look, "up" if cheering else "none", lens, shadow=False)
    bk = popk(t, 1.3, 0.3) if t < t_reveal else 0.0
    if bk > 0:
        cr.save(); cr.translate(735, 418); cr.scale(bk, bk)
        cr.set_source_rgba(0.1, 0.2, 0.35, 0.12); rrect(cr, -78, -30 + 4, 156, 60, 30); cr.fill()
        cr.set_source_rgb(1, 1, 1); rrect(cr, -78, -30, 156, 60, 30); cr.fill()
        cr.new_path(); cr.arc(92, 14, 9, 0, 2 * math.pi); cr.fill(); cr.new_path(); cr.arc(108, 26, 5, 0, 2 * math.pi); cr.fill()
        text(cr, "Hmm...", 0, 0, 40, NAVY)
        cr.restore()
    if register:
        sfx(start + 0.35, "pebble_bip", 0.8, 0.6)
        sfx(start + 1.0, "pebble_hmm", 0.9, 0.6)
    return peek, cheering, PX, PS

def draw_hands(cr, peek, cheering, PX, PS):
    if peek > 0.6 and not cheering:
        y_edge = CARD[1] + 4 + (1 - peek) * 170
        hand(cr, PX - 66, y_edge, PS); hand(cr, PX + 64, y_edge, PS)

def draw_card(cr):
    x, y, w, h = CARD
    cr.set_source_rgba(0.1, 0.2, 0.35, 0.12); rrect(cr, x, y + 14, w, h, 52); cr.fill()
    cr.set_source_rgb(1, 1, 1); rrect(cr, x, y, w, h, 52); cr.fill()

def draw_timer(cr, t, T, t_reveal, t_out, start, register):
    found = t >= t_reveal
    tk = popk(t, 0.9) * (1 - in_back((t - t_out) / 0.45) if t > t_out else 1)
    if tk > 0:
        tl = clamp((t - 1.2) / T)
        remain = max(0, math.ceil(T - (t - 1.2))) if t >= 1.2 else T
        cr.save(); cr.translate(540, 1440); cr.scale(tk, tk)
        bx, bw = -330, 720
        rrect(cr, bx, -22, bw, 44, 22); cr.set_source_rgb(*hexc("#DCE6F2")); cr.fill()
        fw = bw * (1 - tl)
        if fw > 2 and not found:
            col = hexc("#4CD964") if tl < 0.5 else (hexc("#FFC233") if tl < 0.8 else hexc("#FF4D5E"))
            rrect(cr, bx, -22, max(fw, 44), 44, 22); cr.set_source_rgb(*col); cr.fill()
        wob = 0.08 * math.sin(t * 20) if (1.2 < t < t_reveal and T - (t - 1.2) < 3) else 0
        cr.save(); cr.translate(-400, 0); cr.rotate(wob)
        cr.set_source_rgb(*NAVY); cr.arc(0, 0, 58, 0, 2 * math.pi); cr.fill()
        if found:
            cr.set_source_rgb(*GREEN); cr.arc(0, 0, 58, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(-22, 2); cr.line_to(-6, 18); cr.line_to(24, -16); cr.stroke()
        else:
            text(cr, str(remain), 0, 0, 64, WHITE)
        cr.restore(); cr.restore()
    if register:
        for s_ in range(T):
            last3 = T - s_ <= 3
            sfx(start + 1.2 + s_, "tick_hi" if last3 else "tick", 0.75 if last3 else 0.55, -0.6)

def draw_level(cr, L, t, start, register):
    T = L["T"]; dur = level_len(L); n = L["n"]
    t_reveal = 1.2 + T; t_out = dur - 0.45
    off = card_offset(t, t_out)
    if register:
        sfx(start + 0.0, "whoosh", 0.7, 0.4)
        sfx(start + t_out, "whoosh_out", 0.6, -0.4)
    if DRAW_BG:
        background(cr, start + t)
    draw_header(cr, L, t, t_out, start, register)
    if t < t_reveal + 0.15:
        text(cr, "Find the odd one!", 495, 340, 82, NAVY, scale=popk(t, 0.3))
    else:
        k = popk(t, t_reveal + 0.15) * (1 - in_back((t - t_out) / 0.45) if t > t_out else 1)
        text(cr, "FOUND IT!", 480, 340, 104, GREEN, outline=WHITE, ow=16, scale=k)
    cr.save(); cr.translate(off, 0)
    found = t >= t_reveal
    ocx, ocy, cs = cell_center(L, L["odd"])
    peek, cheering, PX, PS = draw_peek(cr, t, start, t_reveal, (ocx, ocy), register)
    draw_card(cr)
    for idx in range(n * n):
        cx, cy, cs = cell_center(L, idx)
        t_in = 0.5 + 0.7 * idx / (n * n)
        if register:
            sfx(start + t_in, "pop%d" % (idx % 6), 0.35, (cx - 540) / 700)
        k = popk(t, t_in, 0.3)
        if k <= 0:
            continue
        bob = 5 * math.sin((start + t) * 2.6 + idx * 0.9)
        alpha = 1.0; sc = k
        if found:
            fp = out_cubic((t - t_reveal) / 0.35)
            if idx == L["odd"]:
                sc = 1 + 0.35 * out_back((t - t_reveal) / 0.45)
            else:
                alpha = 1 - 0.72 * fp
        cr.save(); cr.translate(cx, cy + bob); cr.scale(sc, sc)
        if alpha < 1:
            cr.push_group(); draw_item(cr, L, idx, 0, 0, cs * 0.86); cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
        else:
            draw_item(cr, L, idx, 0, 0, cs * 0.86)
        cr.restore()
    draw_hands(cr, peek, cheering, PX, PS)
    if found:
        rp = out_cubic((t - t_reveal - 0.1) / 0.45)
        if rp > 0:
            cr.set_source_rgb(*GREEN); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.arc(ocx, ocy, cs * 0.62, -math.pi / 2, -math.pi / 2 + 2 * math.pi * rp); cr.stroke()
        confetti(cr, t, t_reveal + 0.05, ocx, ocy, seed=idx_seed(L))
    if register:
        sfx(start + t_reveal, "pebble_gasp", 0.9, 0.5)
        sfx(start + t_reveal + 0.08, "ding", 0.7, (ocx - 540) / 700)
        sfx(start + t_reveal + 0.32, "pebble_yay", 0.95, 0.5)
        sfx(start + t_reveal + 0.05, "sparkle", 0.6, (ocx - 540) / 700)
        sfx(start + t_reveal + 0.15, "pop_big", 0.7, 0.0)
    cr.restore()
    draw_timer(cr, t, T, t_reveal, t_out, start, register)

def idx_seed(L):
    return L.get("seed", 0) * 7 + L["n"] * 13 + 5

# ---------- intro / outro ----------
INTRO = 2.7
INTRO_LINES = [("FIND THE", 118), ("ODD ONE", 168), ("OUT!", 230)]
OUTRO_LINES = ["How many", "did you find?"]
OUTRO = 3.4
SKIP_INTRO = False

def draw_intro(cr, t, start, register):
    background(cr, start + t)
    out = in_back((t - 2.25) / 0.45) if t > 2.25 else 0
    k1 = popk(t, 0.0, 0.25) * (1 - out)
    k2 = popk(t, 0.3, 0.3) * (1 - out)
    k3 = popk(t, 0.62, 0.38) * (1 - out)
    (l1, s1), (l2, s2), (l3, s3) = INTRO_LINES
    text(cr, l1, 540, 560, s1, NAVY, scale=k1)
    text(cr, l2, 540, 730, s2, hexc("#FF9A2E"), outline=NAVY, ow=18, scale=k2, rot=-0.04)
    text(cr, l3, 540, 930, s3, hexc("#FF4D6D"), outline=NAVY, ow=22, scale=k3, rot=0.05)
    kc = popk(t, 1.0) * (1 - out)
    if kc > 0:
        cr.save(); cr.translate(540, 1110); cr.scale(kc, kc)
        rrect(cr, -260, -55, 520, 110, 55); cr.set_source_rgb(*NAVY); cr.fill()
        text(cr, "%d LEVELS" % len(LEVELS), -70, 0, 60, WHITE)
        for i, c in enumerate(("#22C55E", "#FF9F1C", "#FF4D6D")):
            cr.set_source_rgb(*hexc(c)); cr.arc(135 + i * 40, 0, 14, 0, 2 * math.pi); cr.fill()
        cr.restore()
    # pebble bounces in
    if t > 0.9:
        pt = t - 0.9
        yy = 1460 - 520 * (1 - out_cubic(pt / 0.35)) if pt < 0.35 else 1460
        squash = math.sin(min(1, (pt - 0.35) / 0.3) * math.pi) * 0.8 if 0.35 < pt < 0.65 else 0
        yy += out * 700
        mood = "cheer" if 1.25 < t < 1.95 else "idle"
        pebble2(cr, 540, yy, 1.5, start + t, mood, (0, -0.3), "wave", 0.0, squash, wave=t * 9)
    if register:
        sfx(start + 0.0, "pop", 0.8, -0.3)
        sfx(start + 0.3, "pop2", 0.85, 0.3)
        sfx(start + 0.62, "thump", 0.9, 0.0)
        sfx(start + 0.62, "pop_big", 0.6, 0.0)
        sfx(start + 1.0, "pop3", 0.7, 0.0)
        sfx(start + 0.95, "boing", 0.4, 0.0)
        sfx(start + 1.27, "pebble_logo", 1.0, 0.0)
        sfx(start + 2.2, "whoosh_out", 0.6, 0.0)

def draw_outro(cr, t, start, register):
    background(cr, start + t)
    k = popk(t, 0.05)
    text(cr, OUTRO_LINES[0], 540, 430, 96, NAVY, scale=k)
    text(cr, OUTRO_LINES[1], 540, 545, 96, NAVY, scale=popk(t, 0.15))
    for i, xs in enumerate((290, 540, 790)):
        ks = popk(t, 0.45 + 0.3 * i, 0.4)
        if ks > 0:
            cr.save(); cr.translate(xs, 800 - (30 if i == 1 else 0)); cr.scale(ks, ks); cr.rotate(0.15 * math.sin(start + t + i))
            star(cr, 0, 0, 280 if i == 1 else 230, 5); cr.restore()
        if register:
            sfx(start + 0.45 + 0.3 * i, "pop%d" % (3 + i), 0.85, (xs - 540) / 600)
            sfx(start + 0.5 + 0.3 * i, "sparkle", 0.4, (xs - 540) / 600)
    kk = popk(t, 1.55, 0.4)
    text(cr, "SUPER EYES!", 540, 1060, 128, hexc("#FF4D6D"), outline=WHITE, ow=20, scale=kk, rot=-0.03)
    confetti(cr, t, 1.6, 540, 1060, n=70, seed=99, spread=900)
    text(cr, "New puzzles every day!", 540, 1215, 58, NAVY, scale=popk(t, 2.6), alpha=0.9)
    if t > 0.2:
        b = abs(math.sin((t - 0.2) * 5.0)) * 40 if t > 1.55 else 0
        pebble2(cr, 540, 1480 - b, 1.45, start + t, "cheer" if t > 1.55 else "idle", (0, -0.4), "up" if t > 1.55 else "side")
    if register:
        sfx(start + 0.05, "pop", 0.7, -0.2)
        sfx(start + 1.55, "ding2", 0.9, 0.0)
        sfx(start + 1.6, "sparkle2", 0.7, 0.0)
        sfx(start + 1.65, "pebble_giggle", 0.9, 0.0)
        sfx(start + 2.6, "pebble_logo", 0.9, 0.0)

# ---------- scenes ----------
LEVEL_FN = None  # another series can swap in its own (draw function, length function)

def build_scenes():
    scenes = [] if SKIP_INTRO else [("intro", INTRO, lambda cr, t, s, reg: draw_intro(cr, t, s, reg))]
    for i, L in enumerate(LEVELS):
        draw_fn, len_fn = L.get("fn") or (draw_level, level_len)
        scenes.append(("level%d" % (i + 1), len_fn(L), (lambda L, f: lambda cr, t, s, reg: f(cr, L, t, s, reg))(L, draw_fn)))
    scenes.append(("outro", OUTRO, lambda cr, t, s, reg: draw_outro(cr, t, s, reg)))
    return scenes

def register_all(scenes):
    EVENTS.clear()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8); cr = cairo.Context(surf)
    start = 0.0
    for name, dur, fn in scenes:
        fn(cr, 0.0, start, True)
        start += dur
    # de-duplicate (registration runs once per scene at t=0 with all calls)
    seen, out = set(), []
    for e in EVENTS:
        key = (round(e[0], 3), e[1])
        if key not in seen:
            seen.add(key); out.append(e)
    return out, start

_mark = []
def watermark(cr, w, h):
    """The small round Pebble and Msto badge on every frame (YouTube turns its own watermark off on videos for kids).
    Shorts: top left, where YouTube's buttons and title do not cover it. Long videos: bottom right."""
    if not _mark:
        _mark.append(cairo.ImageSurface.create_from_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "watermark.png")))
    size, x, y = (124, 34, 134) if h > w else (150, w - 190, h - 182)
    k = size / _mark[0].get_width()
    cr.save(); cr.identity_matrix(); cr.reset_clip(); cr.translate(x, y); cr.scale(k, k)
    cr.set_source_surface(_mark[0]); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint_with_alpha(0.82)
    cr.restore()


def render_scene(name, dur, fn, start, outdir):
    nframes = int(round(dur * FPS))
    tmp = os.path.join(outdir, name + ".part.mp4"); final = os.path.join(outdir, name + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(nframes):
        cr = cairo.Context(surf)
        fn(cr, f / FPS, start, False)
        watermark(cr, W, H)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, final)
    else:
        sys.exit("ffmpeg failed on " + name)

def still(time_abs, path):
    scenes = build_scenes(); start = 0.0
    for name, dur, fn in scenes:
        if time_abs < start + dur:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            cr = cairo.Context(surf); fn(cr, time_abs - start, start, False); watermark(cr, W, H)
            surf.write_to_png(path); return
        start += dur

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        for i, ts in enumerate(sys.argv[3:]):
            still(float(ts), os.path.join(sys.argv[2], "still_%02d_%s.png" % (i, ts)))
    elif mode == "scenes":
        outdir = sys.argv[2]; only = sys.argv[3:] or None
        scenes = build_scenes(); start = 0.0
        for name, dur, fn in scenes:
            if not only or name in only:
                render_scene(name, dur, fn, start, outdir)
                print("rendered", name, round(dur, 2))
            start += dur
