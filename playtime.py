"""Pebble and Msto Playtime: the Wednesday long video, 1920x1080. Six little games the two friends play
(hide and seek, pass the ball, copy the dance, balloon pop, where is the ball, build a tower).
Every episode shuffles the games and changes what happens in them. Sound effects only: no voice, no music."""
import math
import random

import cairocffi as cairo

import items
import render as R
from marathon import render_scene  # same 1920x1080 encoder settings as the marathon  # noqa: F401

W, H, FPS = 1920, 1080, 30
GY = 850          # the ground line: where the characters' feet are
EP = {"n": 1}
ROUNDS = []       # filled by setup(): the games of this episode
INTRO_LEN, TITLE_LEN, OUTRO_LEN = 5.0, 2.8, 6.0

NAVY, WHITE, GREEN = R.NAVY, R.WHITE, R.GREEN
hexc = R.hexc
COLORS = ["#FF4D5E", "#3D9BFF", "#FFC233", "#4CD964", "#B36BFF", "#FF8A3D"]


def ease(p):
    return R.in_out(p)


def arc(u):
    return 4 * u * (1 - u)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


# ---------------------------------------------------------------- scenery
_bg = None


def background(cr, t):
    global _bg
    if _bg is None:
        _bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(_bg)
        g = cairo.LinearGradient(0, 0, 0, 760)
        g.add_color_stop_rgb(0, *hexc("#9ED8FF")); g.add_color_stop_rgb(1, *hexc("#E9F8FF"))
        c.set_source(g); c.paint()
        c.set_source_rgb(*hexc("#FFE680")); c.arc(1660, 170, 92, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 0.92, 0.5, 0.35); c.arc(1660, 170, 140, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*hexc("#BDE8A0"))
        R.ellipse(c, 400, 800, 700, 150); c.fill()
        c.set_source_rgb(*hexc("#A6DE86")); R.ellipse(c, 1500, 810, 800, 130); c.fill()
        g = cairo.LinearGradient(0, 760, 0, H)
        g.add_color_stop_rgb(0, *hexc("#8FE06C")); g.add_color_stop_rgb(1, *hexc("#5DBE4A"))
        c.set_source(g); c.rectangle(0, 770, W, H - 770); c.fill()
        r = random.Random(5)
        for i in range(46):
            x, y = r.uniform(0, W), r.uniform(800, H - 20)
            c.set_source_rgb(*hexc(r.choice(["#FFFFFF", "#FFE066", "#FF9EC4"]))); c.arc(x, y, r.uniform(5, 9), 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*hexc("#3FA83A")); c.rectangle(x - 1.5, y + 6, 3, 14); c.fill()
    cr.set_source_surface(_bg); cr.paint()
    r = random.Random(8)
    for i in range(5):
        cx = (r.uniform(0, W + 400) + t * r.uniform(8, 20)) % (W + 400) - 200
        cy = r.uniform(70, 330); s = r.uniform(0.8, 1.5)
        cr.set_source_rgba(1, 1, 1, 0.9)
        for dx, dy, rr in ((0, 0, 48), (50, 14, 38), (-52, 16, 36), (20, -26, 40)):
            cr.arc(cx + dx * s, cy + dy * s, rr * s, 0, 2 * math.pi); cr.fill()


# ---------------------------------------------------------------- characters
def shadow(cr, x, gy, rx, k=1.0):
    cr.set_source_rgba(0.08, 0.25, 0.1, 0.28 * k)
    R.ellipse(cr, x, gy + 6, rx * k, rx * 0.13 * k); cr.fill()


PEB_K, MST_K = 1.3, 1.3


def peb(cr, x, gy, s, t, mood="idle", arms="side", look=(0, 0), sq=0.0, jump=0.0, rot=0.0, lid=None, wave=0.0):
    s = s * PEB_K
    shadow(cr, x, gy, 100 * s, clamp(1 - jump / 600, 0.5, 1))
    cr.save(); cr.translate(x, gy - jump - 82 * s)
    if rot:
        cr.rotate(rot)
    R.pebble2(cr, 0, 0, s, t, mood, look, arms, 0.0, sq, wave=wave, shadow=False, lid=lid)
    cr.restore()


_fox = {}


def msto(cr, x, gy, s, t, mood="smile", jump=0.0, flip=False, rot=0.0, sq=0.0):
    import fox as F
    s = s * MST_K
    if mood not in _fox:
        _fox[mood] = F.fox(mood, (-0.45, 0.05))
    shadow(cr, x, gy, 357 * s, clamp(1 - jump / 600, 0.5, 1))
    bob = 5 * math.sin(t * 2.2)
    cr.save(); cr.translate(x, gy - 245 * s - jump - bob)
    if rot:
        cr.rotate(rot)
    cr.scale(-1 if flip else 1, 1)
    cr.scale(s * (1 + 0.25 * sq), s * (1 - 0.25 * sq))
    cr.set_source_surface(_fox[mood], -500, -600); cr.paint()
    cr.restore()


def burst(cr, x, y, t, t0, n=12, seed=1, power=330, life=0.7):
    d = t - t0
    if d < 0 or d > life:
        return
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); v = r.uniform(0.5, 1.0) * power
        cr.set_source_rgba(*hexc(r.choice(COLORS)), clamp(1 - d / life))
        cr.arc(x + math.cos(a) * v * d, y + math.sin(a) * v * d + 400 * d * d, r.uniform(6, 12), 0, 2 * math.pi); cr.fill()


def chip(cr, text, x, y, size=84, col=NAVY, k=1.0, outline=None):
    R.text(cr, text, x, y, size, col, outline=outline, ow=18 if outline else 0, scale=k)


def badge(cr, x, y, label, k=1.0, col="#22C55E", r=46):
    if k <= 0:
        return
    cr.save(); cr.translate(x, y); cr.scale(k, k)
    cr.set_source_rgb(1, 1, 1); cr.arc(0, 0, r + 6, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc(col)); cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill()
    R.text(cr, str(label), 0, 2, r * 1.15, WHITE)
    cr.restore()


# ---------------------------------------------------------------- props
def prop_bush(cr, x, gy, s=1.0):
    cr.save(); cr.translate(x, gy); cr.scale(s, s)
    for dx, dy, rr, col in ((-95, -110, 105, "#2F9E4F"), (95, -105, 108, "#2F9E4F"), (0, -170, 125, "#3DB85D"), (-30, -90, 95, "#46C468")):
        cr.set_source_rgb(*hexc(col)); cr.arc(dx, dy, rr, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc("#FF6B81"))
    for dx, dy in ((-80, -190), (60, -130), (110, -200), (-20, -250)):
        cr.arc(dx, dy, 15, 0, 2 * math.pi); cr.fill()
    cr.restore()


def prop_box(cr, x, gy, s=1.0):
    cr.save(); cr.translate(x, gy); cr.scale(s, s)
    R.rrect(cr, -150, -300, 300, 300, 22); cr.set_source_rgb(*hexc("#D9A066")); cr.fill_preserve()
    cr.set_source_rgb(*hexc("#A8743C")); cr.set_line_width(8); cr.stroke()
    cr.set_source_rgb(*hexc("#EBC28F")); cr.rectangle(-26, -300, 52, 300); cr.fill()
    cr.set_source_rgb(*hexc("#A8743C")); cr.set_line_width(6)
    cr.move_to(-150, -230); cr.line_to(150, -230); cr.stroke()
    cr.restore()


def prop_tree(cr, x, gy, s=1.0):
    cr.save(); cr.translate(x, gy); cr.scale(s, s)
    R.rrect(cr, -48, -230, 96, 230, 24); cr.set_source_rgb(*hexc("#A9703F")); cr.fill()
    for dx, dy, rr, col in ((-100, -300, 105, "#2F9E4F"), (100, -295, 105, "#2F9E4F"), (0, -370, 130, "#3DB85D"), (0, -270, 115, "#46C468")):
        cr.set_source_rgb(*hexc(col)); cr.arc(dx, dy, rr, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc("#FF5C5C"))
    for dx, dy in ((-60, -330), (70, -280), (10, -400)):
        cr.arc(dx, dy, 16, 0, 2 * math.pi); cr.fill()
    cr.restore()


PROPS = dict(bush=prop_bush, box=prop_box, tree=prop_tree)


def ball(cr, x, y, r, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    cr.new_path(); cr.arc(0, 0, r, 0, 2 * math.pi); cr.clip()
    for i, col in enumerate(("#FF4D5E", "#FFFFFF", "#3D9BFF", "#FFFFFF", "#FFC233", "#FFFFFF")):
        cr.set_source_rgb(*hexc(col)); cr.move_to(0, 0); cr.arc(0, 0, r * 1.1, i * math.pi / 3, (i + 1) * math.pi / 3); cr.fill()
    cr.restore()
    cr.save(); cr.translate(x, y)
    cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(4); cr.arc(0, 0, r, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.5); R.ellipse(cr, -r * 0.35, -r * 0.4, r * 0.2, r * 0.12); cr.fill()
    cr.restore()


def balloon(cr, x, y, r, col):
    cr.set_source_rgba(0.3, 0.4, 0.5, 0.8); cr.set_line_width(3)
    cr.move_to(x, y + r * 1.15); cr.curve_to(x - 14, y + r * 1.6, x + 14, y + r * 2.0, x, y + r * 2.5); cr.stroke()
    cr.set_source_rgb(*hexc(col))
    cr.move_to(x, y + r * 1.0); cr.line_to(x - 12, y + r * 1.22); cr.line_to(x + 12, y + r * 1.22); cr.close_path(); cr.fill()
    R.ellipse(cr, x, y, r * 0.88, r * 1.1); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.5); R.ellipse(cr, x - r * 0.3, y - r * 0.4, r * 0.14, r * 0.26); cr.fill()


def cup(cr, x, gy, col, w=220, h=250):
    cr.save(); cr.translate(x, gy)
    cr.move_to(-w / 2, 0); cr.line_to(-w * 0.38, -h); cr.line_to(w * 0.38, -h); cr.line_to(w / 2, 0); cr.close_path()
    cr.set_source_rgb(*hexc(col)); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.9)
    cr.move_to(-w * 0.45, -h * 0.28); cr.line_to(w * 0.45, -h * 0.28); cr.line_to(w * 0.43, -h * 0.4); cr.line_to(-w * 0.43, -h * 0.4); cr.close_path(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.rectangle(-w * 0.3, -h * 0.9, 20, h * 0.4); cr.fill()
    cr.restore()


def block(cr, x, y, w, h, col):
    R.rrect(cr, x - w / 2, y - h / 2, w, h, 16); cr.set_source_rgb(*hexc(col)); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.3); R.rrect(cr, x - w / 2 + 12, y - h / 2 + 10, w - 24, 16, 8); cr.fill()


# ---------------------------------------------------------------- rounds
class Round:
    def __init__(self, name, dur, draw, ev):
        self.name, self.dur, self.draw, self.ev = name, dur, draw, ev


def hide_round(rng):
    xs = [620, 1010, 1400]
    kinds = ["bush", "box", "tree"]; rng.shuffle(kinds)
    hide = rng.randrange(3)
    order = [0, 1, 2]; rng.shuffle(order)
    checks = order[:order.index(hide) + 1]
    t_check = 8.0
    per = 2.7
    t_found = t_check + per * (len(checks) - 1) + 1.4
    dur = t_found + 3.8
    ev = [(0.9, "cnt0", 0.7, -0.5), (1.7, "cnt1", 0.7, -0.5), (2.5, "cnt2", 0.7, -0.5), (0.4, "whoosh", 0.5, 0.5),
          (2.55, "pop", 0.8, 0.3), (3.0, "pebble_bip", 0.8, -0.3), (3.0, "pop2", 0.6, 0.0)]
    segs = []   # Pebble walking: (t0, t1, x0, x1)
    px = 260.0
    for i, c in enumerate(checks):
        ts = t_check + per * i
        tx = xs[c] - 330
        segs.append((ts, ts + 1.0, px, tx)); px = tx
        for k in range(4):
            ev.append((ts + 0.12 + 0.25 * k, "tick", 0.5, -0.3))
        if c != hide:
            ev += [(ts + 1.4, "thump", 0.5, 0.0), (ts + 1.55, "pebble_hmm", 0.9, -0.3), (ts + 2.2, "whoosh_out", 0.3, 0.0)]
    ev += [(0.35, "msto_yip", 0.6, 0.5), (1.4, "msto_bip", 0.4, 0.5), (2.6, "msto_giggle", 0.45, 0.2),
           (t_found + 0.02, "msto_yip", 0.95, 0.3), (t_found + 0.7, "msto_yay", 0.9, 0.4), (t_found + 1.6, "msto_giggle", 0.8, 0.4)]
    for i, c in enumerate(checks[:-1]):
        ev.append((t_check + per * i + 1.7, "msto_giggle", 0.35, 0.2))
    ev += [(t_found, "thump", 0.6, 0.0), (t_found + 0.05, "pebble_gasp", 0.9, -0.2), (t_found + 0.1, "boing", 0.7, 0.3),
           (t_found + 0.2, "ding", 0.8, 0.0), (t_found + 0.25, "sparkle", 0.7, 0.0), (t_found + 0.5, "pebble_yay", 0.9, -0.3),
           (t_found + 0.9, "pebble_giggle", 0.8, 0.3)]
    for k in range(5):
        ev.append((3.4 + 0.5 * k, "tick" if k % 2 else "tick_hi", 0.25, 0.0))

    def pebble_x(t):
        x = 260.0
        for t0, t1, a, b in segs:
            if t >= t1:
                x = b
            elif t > t0:
                x = a + (b - a) * ease((t - t0) / (t1 - t0)); break
            else:
                break
        return x

    def draw(cr, t, start):
        background(cr, start + t)
        T = start + t
        # texts
        if t < 3.0:
            chip(cr, "Hide and seek!", 960, 150, 100, NAVY, R.popk(t, 0.2))
        elif t < t_found:
            chip(cr, "Where is Msto?", 960, 150, 100, NAVY, R.popk(t, 3.0))
        else:
            chip(cr, "FOUND MSTO!", 960, 150, 112, GREEN, R.popk(t, t_found + 0.3), outline=WHITE)
        # Msto
        run0, run1 = 0.3, 2.45
        if t < run1:
            u = clamp((t - run0) / (run1 - run0))
            mx = 2150 + (xs[hide] - 2150) * ease(u)
            hop = abs(math.sin(t * 9)) * 40 if 0 < u < 1 else 0
        else:
            mx, hop = xs[hide], 0
        found = t >= t_found
        mood = "happy" if found else "smile"
        if found:
            hop = max(0.0, 60 * abs(math.sin((t - t_found) * 6))) if t < t_found + 3.0 else 0
        mfront = t < run1
        if mfront:
            msto(cr, mx, GY - 2, 0.30, T, mood, hop)
        else:
            msto(cr, mx, GY - 2, 0.30, T, mood, hop)
        # props (over Msto), with a slide when Pebble lifts one
        for i in range(3):
            slide = 0.0
            shake = 0.0
            if 2.45 < t < 2.9 and i == hide:
                shake = 10 * math.sin((t - 2.45) * 40)
            for j, c in enumerate(checks):
                ts = t_check + per * j
                if c == i:
                    if c == hide:
                        slide = 900 * R.out_cubic((t - ts - 1.4) / 0.6) if t > ts + 1.4 else 0
                    else:
                        slide = 300 * math.sin(clamp((t - ts - 1.4) / 0.9) * math.pi) ** 0.6 if t > ts + 1.4 else 0
            shadow(cr, xs[i] + shake, GY + 12, 150)
            PROPS[kinds[i]](cr, xs[i] + shake, GY + 12 - slide)
            if not found and 3.0 < t < t_check and i not in checks[:0]:
                kq = R.popk(t, 3.2 + 0.2 * i, 0.3)
                bounce = 12 * math.sin(T * 5 + i)
                if kq > 0:
                    badge(cr, xs[i], GY - 400 + bounce, "?", kq, "#FF9F1C", 52)
        if found:
            burst(cr, xs[hide], GY - 180, t, t_found, 18, 4)
            R.confetti(cr, t, t_found + 0.1, xs[hide], GY - 260, n=70, seed=3, spread=1000)
        # counting numbers above Pebble
        for k, tt in enumerate((0.9, 1.7, 2.5)):
            if tt <= t < tt + 0.8:
                chip(cr, str(k + 1), 260, GY - 380, 130, hexc("#FF9A2E"), R.popk(t, tt, 0.25), outline=NAVY)
        # Pebble
        x = pebble_x(t)
        if t < 3.0:
            peb(cr, 260, GY, 1.2, T, "idle", "none", lid=1.0)
        else:
            walking = any(t0 < t < t1 for t0, t1, a, b in segs)
            jump = abs(math.sin(t * 11)) * 28 if walking else 0
            if found:
                bj = max(0.0, 70 * abs(math.sin((t - t_found) * 6))) if t < t_found + 3.0 else 0
                peb(cr, x, GY, 1.2, T, "cheer", "up", jump=bj)
            else:
                look = (-0.6 + 1.2 * ((math.sin(T * 1.7) + 1) / 2), 0.1)
                if t > t_check:
                    look = (1, 0)
                peb(cr, x, GY, 1.2, T, "search", "none", look, jump=jump)
    return Round("hide", dur, draw, ev)


def ball_round(rng, N):
    px, mx = 560, 1400
    hand_y = GY - 210
    t0, D = 2.0, 1.1
    dur = t0 + N * D + 3.6
    ev = [(0.3, "whoosh", 0.5, 0.0), (1.0, "pebble_bip", 0.8, -0.3)]
    for k in range(N):
        ts = t0 + k * D
        ev += [(ts, "whoosh", 0.5, -0.4 if k % 2 == 0 else 0.4), (ts + D, "pop2", 0.8, 0.5 if k % 2 == 0 else -0.5),
               (ts + D + 0.05, "msto_yip" if k % 2 == 0 else "pebble_bip", 0.7, 0.5 if k % 2 == 0 else -0.5),
               (ts + D + 0.02, "cnt%d" % min(k, 11), 0.9, 0.0)]
    te = t0 + N * D
    ev += [(te + 0.1, "ding2", 0.9, 0.0), (te + 0.15, "sparkle2", 0.7, 0.0), (te + 0.3, "pebble_yay", 0.9, -0.3), (te + 0.5, "msto_yay", 0.9, 0.4), (te + 0.8, "pebble_giggle", 0.8, 0.3),
           (te + 1.4, "msto_giggle", 0.8, 0.4)]

    def draw(cr, t, start):
        T = start + t
        background(cr, T)
        done = t >= te
        if not done:
            chip(cr, "Count the passes!", 960, 140, 100, NAVY, R.popk(t, 0.2))
        else:
            chip(cr, "%d PASSES!" % N, 960, 140, 118, GREEN, R.popk(t, te + 0.2), outline=WHITE)
        # who is catching / throwing
        k = int((t - t0) // D) if t >= t0 else -1
        catch_sq = [0.0, 0.0]
        for j in range(N):
            tc = t0 + (j + 1) * D
            if tc <= t < tc + 0.3:
                catch_sq[0 if j % 2 else 1] = math.sin((t - tc) / 0.3 * math.pi)
        # ball
        if t < t0:
            bx, by = px + 70, hand_y + 8 * math.sin(T * 5)
        elif not done:
            u = (t - t0) % D / D
            a, b = (px + 70, mx - 70) if k % 2 == 0 else (mx - 70, px + 70)
            bx = a + (b - a) * u; by = hand_y - 340 * arc(u)
        else:
            last_from_p = (N % 2 == 1)
            bx = (mx - 70) if last_from_p else (px + 70); by = hand_y
        for who, cx in ((0, px), (1, mx)):
            hop = 0
            if t >= t0 and not done:
                kk = int((t - t0) // D); uu = ((t - t0) % D) / D
                thrower = 0 if kk % 2 == 0 else 1
                if who == thrower and uu < 0.25:
                    hop = 40 * math.sin(uu / 0.25 * math.pi)
            if done:
                hop = max(0.0, 60 * abs(math.sin((t - te) * 6))) if t < te + 3 else 0
            sq = catch_sq[who]
            if who == 0:
                peb(cr, cx, GY, 1.25, T, "cheer" if done else "idle", "up" if done else "side", jump=hop, sq=sq)
            else:
                msto(cr, cx, GY + 10, 0.42, T, "happy" if done else "smile", hop, sq=sq)
        ball(cr, bx, by, 50, T * 6)
        # counter
        for j in range(N):
            tc = t0 + (j + 1) * D
            if tc <= t < tc + D and not done:
                badge(cr, 960, 360, j + 1, R.popk(t, tc, 0.25), COLORS[j % 6], 78)
        if done:
            R.confetti(cr, t, te + 0.15, 960, 400, n=70, seed=N, spread=1000)
    return Round("ball", dur, draw, ev)


MOVES = ["jump", "spin", "wiggle", "squish", "step"]
MOVE_SND = dict(jump="boing", spin="whoosh", wiggle="pop3", squish="thump", step="tick_hi")
MOVE_COL = dict(jump="#22C55E", spin="#3D9BFF", wiggle="#B36BFF", squish="#FF9F1C", step="#FF4D6D")


def move(kind, u):
    """The pose a character takes in a dance move at progress u (0..1): dx, jump, rot, squash."""
    if kind == "jump":
        sq = 0.5 * (max(0, 0.2 - u) / 0.2 + max(0, u - 0.8) / 0.2)
        return 0, 190 * arc(u), 0, sq
    if kind == "spin":
        return 0, 70 * math.sin(math.pi * u), 2 * math.pi * ease(u), 0
    if kind == "wiggle":
        return 0, 0, 0.3 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0
    if kind == "squish":
        return 0, 0, 0, abs(math.sin(2 * math.pi * u)) * 1.3
    return 100 * math.sin(2 * math.pi * u), 18 * abs(math.sin(4 * math.pi * u)), 0, 0


def move_icon(cr, kind, x, y, k):
    if k <= 0:
        return
    col = hexc(MOVE_COL[kind])
    cr.save(); cr.translate(x, y); cr.scale(k, k)
    cr.set_source_rgb(1, 1, 1); cr.arc(0, 0, 70, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*col); cr.set_line_width(12); cr.set_line_cap(1); cr.set_line_join(1)
    if kind == "jump":
        cr.move_to(0, 34); cr.line_to(0, -34); cr.move_to(-24, -10); cr.line_to(0, -36); cr.line_to(24, -10); cr.stroke()
    elif kind == "squish":
        cr.move_to(0, -34); cr.line_to(0, 34); cr.move_to(-24, 10); cr.line_to(0, 36); cr.line_to(24, 10); cr.stroke()
    elif kind == "spin":
        cr.arc(0, 0, 34, 0.4, 2 * math.pi - 0.9); cr.stroke()
        cr.move_to(20, -42); cr.line_to(38, -24); cr.line_to(12, -18); cr.close_path(); cr.fill()
    elif kind == "wiggle":
        cr.move_to(-40, 0)
        cr.curve_to(-26, -34, -14, -34, 0, 0); cr.curve_to(14, 34, 26, 34, 40, 0); cr.stroke()
    else:
        cr.move_to(-38, 0); cr.line_to(38, 0); cr.move_to(-16, -20); cr.line_to(-38, 0); cr.line_to(-16, 20)
        cr.move_to(16, -20); cr.line_to(38, 0); cr.line_to(16, 20); cr.stroke()
    cr.restore()


def dance_round(rng, L):
    seq = [rng.choice(MOVES)]
    while len(seq) < L:
        seq.append(rng.choice([m for m in MOVES if m != seq[-1]]))
    D = 1.5
    t_m0 = 1.6
    t_p0 = t_m0 + L * D + 1.4
    t_f0 = t_p0 + L * D + 0.6
    dur = t_f0 + 3.0
    ev = [(0.3, "whoosh", 0.5, 0.0), (0.9, "pebble_bip", 0.8, -0.3)]
    for base, pan in ((t_m0, 0.5), (t_p0, -0.5)):
        for i, m in enumerate(seq):
            ts = base + i * D
            ev += [(ts, "pop", 0.6, pan), (ts + 0.15, MOVE_SND[m], 0.8, pan), (ts + D - 0.3, "pop2", 0.4, pan),
                   (ts + 0.05, "msto_bip" if base == t_m0 else "pebble_bip", 0.6, pan),
                   (ts + 0.75, "msto_yip" if base == t_p0 else "pebble_bip", 0.45, 0.5 if base == t_p0 else -0.4)]
            if m == "wiggle":
                ev += [(ts + 0.3 + 0.22 * j, "pop%d" % (j % 4), 0.5, pan) for j in range(4)]
    ev += [(t_p0 - 0.9, "pebble_hmm", 0.7, -0.3), (t_p0 - 0.6, "msto_bip", 0.6, 0.5), (t_f0 + 0.4, "msto_yay", 0.9, 0.4), (t_f0 + 1.5, "msto_giggle", 0.8, 0.4), (t_f0, "ding2", 0.9, 0.0), (t_f0 + 0.05, "sparkle2", 0.7, 0.0),
           (t_f0 + 0.2, "boing", 0.7, 0.0), (t_f0 + 0.2 + 0.6, "boing", 0.7, 0.0), (t_f0 + 0.3, "pebble_yay", 0.9, -0.3),
           (t_f0 + 0.9, "pebble_giggle", 0.8, 0.3)]
    px, mx = 600, 1380

    def draw(cr, t, start):
        T = start + t
        background(cr, T)
        # progress dots
        for i in range(L):
            cr.set_source_rgb(1, 1, 1); cr.arc(960 + (i - (L - 1) / 2) * 70, 250, 24, 0, 2 * math.pi); cr.fill()
            filled = t >= t_m0 + (i + 1) * D * 0.6 and t < t_p0
            filled = filled or (t >= t_p0 + i * D + 0.5)
            if filled:
                cr.set_source_rgb(*hexc(MOVE_COL[seq[i]])); cr.arc(960 + (i - (L - 1) / 2) * 70, 250, 17, 0, 2 * math.pi); cr.fill()
        if t < t_m0 + L * D:
            chip(cr, "Watch Msto!", 960, 140, 100, NAVY, R.popk(t, 0.2))
        elif t < t_f0:
            chip(cr, "Now you!", 960, 140, 110, hexc("#FF4D6D"), R.popk(t, t_p0 - 1.0))
        else:
            chip(cr, "GREAT DANCING!", 960, 140, 104, GREEN, R.popk(t, t_f0 + 0.2), outline=WHITE)
        # poses
        pose = {"p": (0, 0, 0, 0), "m": (0, 0, 0, 0)}
        icon = None
        for who, base in (("m", t_m0), ("p", t_p0)):
            for i, m in enumerate(seq):
                ts = base + i * D
                if ts <= t < ts + D:
                    pose[who] = move(m, (t - ts) / D)
                    icon = (who, m, R.popk(t, ts, 0.25))
        if t >= t_f0:
            u = (t - t_f0) / 0.6 % 1.0
            pose["p"] = pose["m"] = (0, 150 * arc(u), 0, 0)
            if t > t_f0 + 2.4:
                pose["p"] = pose["m"] = (0, 0, 0, 0)
        dx, jp, rt, sq = pose["p"]
        pm = "cheer" if (t >= t_f0 or (t_p0 <= t and icon and icon[0] == "p")) else ("think" if t_m0 <= t < t_p0 else "idle")
        peb(cr, px + dx, GY, 1.3, T, pm, "up" if t >= t_f0 else "side", jump=jp, rot=rt, sq=sq)
        dx, jp, rt, sq = pose["m"]
        msto(cr, mx + dx, GY + 10, 0.44, T, "happy" if (t >= t_f0 or (icon and icon[0] == "m")) else "smile", jp, rot=rt, sq=sq)
        if icon:
            who, m, k = icon
            move_icon(cr, m, (px if who == "p" else mx), GY - 520, k)
        if t >= t_f0:
            R.confetti(cr, t, t_f0 + 0.1, 960, 300, n=80, seed=L, spread=1100)
    return Round("dance", dur, draw, ev)


def balloon_round(rng, N):
    xs = sorted(rng.sample(range(420, 1500, 120), N))
    ys = [rng.randrange(400, 560) for _ in range(N)]
    cols = [COLORS[i % 6] for i in range(N)]
    rng.shuffle(cols)
    t0, D = 2.8, 1.0
    dur = t0 + N * D + 3.4
    ev = [(0.3, "whoosh", 0.5, 0.0)]
    for i in range(N):
        ev.append((0.5 + 0.12 * i, "pop%d" % (i % 6), 0.3, (xs[i] - 960) / 1000))
        tp = t0 + i * D
        ev += [(tp + 0.05, "boing", 0.35, -0.3), (tp + 0.65, "pop_big", 0.7, (xs[i] - 960) / 1000), (tp + 0.68, "cnt%d" % min(i, 11), 0.9, 0.0), (tp + 0.8, "msto_yip", 0.5, 0.6)]
    te = t0 + N * D
    ev += [(te + 0.1, "ding2", 0.9, 0.0), (te + 0.15, "sparkle2", 0.7, 0.0), (te + 0.3, "pebble_yay", 0.9, -0.3), (te + 0.5, "msto_yay", 0.9, 0.4), (te + 0.8, "pebble_giggle", 0.8, 0.3),
           (te + 1.5, "msto_giggle", 0.8, 0.4)]

    def draw(cr, t, start):
        T = start + t
        background(cr, T)
        done = t >= te
        if not done:
            chip(cr, "Pop the balloons!", 960, 140, 100, NAVY, R.popk(t, 0.2))
        else:
            chip(cr, "%d BALLOONS!" % N, 960, 140, 118, GREEN, R.popk(t, te + 0.2), outline=WHITE)
        # Pebble position and jump
        x, jump = 300.0, 0.0
        prev = 300.0
        for i in range(N):
            ts = t0 + i * D
            if t >= ts + 0.45:
                prev = xs[i]; x = xs[i]
                if t < ts + D:
                    u = (t - ts - 0.45) / (D - 0.45); jump = 210 * arc(u)
            elif t >= ts:
                x = prev + (xs[i] - prev) * ease((t - ts) / 0.45)
                break
            else:
                break
        # balloons
        for i in range(N):
            kin = R.popk(t, 0.5 + 0.12 * i, 0.6)
            tp = t0 + i * D + 0.65
            if kin <= 0 or t >= tp:
                if t >= tp:
                    burst(cr, xs[i], ys[i], t, tp, 12, i + 3, 300, 0.6)
                    badge(cr, xs[i], ys[i] - 120 - 60 * clamp((t - tp) / 0.5), i + 1, R.popk(t, tp, 0.25), cols[i], 46) if t < tp + 1.0 else None
                continue
            by = ys[i] + 12 * math.sin(T * 2 + i) + (1 - kin) * 700
            balloon(cr, xs[i], by, 64, cols[i])
        peb(cr, x, GY, 1.15, T, "cheer" if (jump > 0 or done) else "idle", "up" if (jump > 0 or done) else "side", jump=jump if not done else max(0.0, 60 * abs(math.sin((t - te) * 6))) if t < te + 3 else 0)
        msto(cr, 1750, GY + 10, 0.34, T, "happy" if jump > 0 or done else "smile",
             (40 * abs(math.sin(T * 6))) if (jump > 0 or done) else 0, flip=False)
        if done:
            R.confetti(cr, t, te + 0.1, 960, 350, n=70, seed=N + 5, spread=1000)
    return Round("balloon", dur, draw, ev)


def cups_round(rng, swaps, d):
    xs = [640, 960, 1280]
    cols = ["#FF4D5E", "#3D9BFF", "#FFC233"]; rng.shuffle(cols)
    slot = [0, 1, 2]                 # slot of cup c
    ball_cup = rng.randrange(3)
    moves = []
    t_sw = 3.2
    for s in range(swaps):
        a, b = rng.sample([0, 1, 2], 2)
        ca = slot.index(a); cb = slot.index(b)
        moves.append((t_sw + s * d, ca, cb, slot[ca], slot[cb]))
        slot[ca], slot[cb] = slot[cb], slot[ca]
    final_slot = list(slot)
    t_end = t_sw + swaps * d
    t_ask = t_end + 0.5
    t_rev = t_ask + 4.6
    dur = t_rev + 3.8
    ev = [(0.3, "pop", 0.6, -0.5), (0.45, "pop2", 0.6, 0.0), (0.6, "pop3", 0.6, 0.5), (1.2, "boing", 0.5, 0.0),
          (1.25, "pebble_bip", 0.8, -0.3), (2.5, "thump", 0.6, 0.0)]
    for m in moves:
        ev += [(m[0], "whoosh", 0.35, 0.0), (m[0] + d * 0.9, "tick_hi", 0.5, 0.0)]
    ev += [(t_ask, "pebble_hmm", 0.8, -0.3), (t_ask + 0.8, "msto_hmm", 0.6, 0.5), (1.3, "msto_bip", 0.5, 0.5),
           (t_rev + 0.15, "msto_gasp", 0.8, 0.5), (t_rev + 0.5, "msto_yay", 0.9, 0.4), (t_rev + 1.5, "msto_giggle", 0.8, 0.4), (t_rev, "boing", 0.7, 0.0), (t_rev + 0.1, "pebble_gasp", 0.9, -0.2),
           (t_rev + 0.2, "ding", 0.8, 0.0), (t_rev + 0.25, "sparkle", 0.7, 0.0), (t_rev + 0.5, "pebble_yay", 0.9, -0.3),
           (t_rev + 1.0, "pebble_giggle", 0.8, 0.3)]
    for k in range(4):
        ev.append((t_ask + 0.5 + k, "tick", 0.3, 0.0))

    def cup_xy(c, t):
        sl = [0, 1, 2]
        for (ts, ca, cb, _a, _b) in moves:
            if t >= ts + d:
                sl[ca], sl[cb] = sl[cb], sl[ca]
            elif t > ts:
                if c in (ca, cb):
                    other = cb if c == ca else ca
                    u = ease((t - ts) / d)
                    x = xs[sl[c]] + (xs[sl[other]] - xs[sl[c]]) * u
                    return x, (-90 if c == ca else 45) * math.sin(math.pi * u)
                break
            else:
                break
        return xs[sl[c]], 0.0

    def draw(cr, t, start):
        T = start + t
        background(cr, T)
        if t < 2.6:
            chip(cr, "Watch the ball!", 960, 140, 100, NAVY, R.popk(t, 0.2))
        elif t < t_ask:
            chip(cr, "Shuffle!", 960, 140, 100, hexc("#FF9F1C"), R.popk(t, 2.7))
        elif t < t_rev:
            chip(cr, "Where is the ball?", 960, 140, 100, NAVY, R.popk(t, t_ask))
        else:
            chip(cr, "HERE IT IS!", 960, 140, 118, GREEN, R.popk(t, t_rev + 0.3), outline=WHITE)
        # cups
        for c in range(3):
            kin = R.popk(t, 0.3 + 0.15 * c, 0.5)
            if kin <= 0:
                continue
            x, y = cup_xy(c, t)
            lift = 0.0
            if c == ball_cup:
                if 1.2 <= t < 2.9:
                    lift = 200 * (R.out_cubic((t - 1.2) / 0.4) if t < 2.4 else 1 - ease((t - 2.4) / 0.4))
                if t >= t_rev:
                    lift = 200 * R.out_cubic((t - t_rev) / 0.4)
            gy = GY - 20 - (1 - kin) * 600 + y - lift
            if c == ball_cup and lift > 5:
                ball(cr, x, GY - 70, 56, 0.4)
            shadow(cr, x, GY - 15, 120)
            cup(cr, x, gy, cols[c])
            if t_ask + 0.2 < t < t_rev:
                kq = R.popk(t, t_ask + 0.2 + 0.2 * c, 0.3)
                if kq > 0:
                    badge(cr, x, GY - 360 + 12 * math.sin(T * 5 + c), "?", kq, "#FF9F1C", 48)
        mood = "think" if t_ask <= t < t_rev else ("cheer" if t >= t_rev else "idle")
        hop = max(0.0, 60 * abs(math.sin((t - t_rev) * 6))) if t_rev <= t < t_rev + 3 else 0
        peb(cr, 270, GY, 1.2, T, mood, "up" if t >= t_rev else "side", jump=hop)
        msto(cr, 1660, GY + 10, 0.4, T, "happy" if t >= t_rev else ("think" if t_ask <= t < t_rev else "smile"), hop)
        if t >= t_rev:
            R.confetti(cr, t, t_rev + 0.1, xs[ball_cup] if False else cup_xy(ball_cup, t)[0], 500, n=70, seed=swaps, spread=1000)
    return Round("cups", dur, draw, ev)


def tower_round(rng, N):
    t0, D = 1.8, 1.0
    dur = t0 + N * D + 3.8
    cols = [COLORS[i % 6] for i in range(N)]
    rng.shuffle(cols)
    jit = [rng.randrange(-16, 17) for _ in range(N)]
    bw, bh = 250, min(96, 470 // N)
    base = 960
    ev = [(0.3, "whoosh", 0.5, 0.0)]
    for k in range(N):
        ts = t0 + k * D
        ev += [(ts, "whoosh", 0.3, 0.0), (ts + 0.45, "thump", 0.7, 0.0), (ts + 0.47, "cnt%d" % min(k, 11), 0.9, 0.0), (ts + 0.6, "msto_bip" if k % 2 else "pebble_bip", 0.45, 0.4 if k % 2 else -0.4)]
    te = t0 + N * D
    ev += [(te + 0.1, "ding2", 0.9, 0.0), (te + 0.15, "sparkle2", 0.7, 0.0), (te + 0.3, "pebble_yay", 0.9, -0.3),
           (te + 0.4, "pop_big", 0.7, 0.0), (te + 0.9, "pebble_giggle", 0.8, 0.3), (te + 0.5, "msto_yay", 0.9, 0.4),
           (te + 1.6, "msto_giggle", 0.8, 0.4)]
    for k in range(5):
        ev.append((te + 1.0 + 0.2 * k, "pop%d" % k, 0.4, 0.0))

    def draw(cr, t, start):
        T = start + t
        background(cr, T)
        done = t >= te
        if not done:
            chip(cr, "Build a tower!", 960, 140, 100, NAVY, R.popk(t, 0.2))
        else:
            chip(cr, "%d BLOCKS!" % N, 960, 140, 118, GREEN, R.popk(t, te + 0.2), outline=WHITE)
        wob = 0.0
        if done:
            wob = 0.035 * math.sin((t - te) * 8) * clamp(1 - (t - te) / 2.5)
        cr.save(); cr.translate(base, GY - 10); cr.rotate(wob); cr.translate(-base, -(GY - 10))
        shadow(cr, base, GY - 8, 190)
        top = GY - 10
        for k in range(N):
            ts = t0 + k * D
            if t < ts:
                break
            y_rest = GY - 10 - bh / 2 - k * bh
            u = (t - ts) / 0.45
            if u < 1:
                y = y_rest - (1 - u * u) * 900
                sq = 0.0
            else:
                y = y_rest
                sq = math.sin(clamp((t - ts - 0.45) / 0.3) * math.pi) * 0.18
            cr.save(); cr.translate(base + jit[k], y + bh / 2); cr.scale(1 + sq * 0.5, 1 - sq)
            block(cr, 0, -bh / 2, bw, bh, cols[k])
            cr.restore()
            if u >= 1 and t < ts + 0.45 + D:
                badge(cr, base - bw / 2 - 70 + jit[k], y_rest, k + 1, R.popk(t, ts + 0.45, 0.25), cols[k], 40)
        if done:
            ks = R.popk(t, te + 0.1, 0.5)
            if ks > 0.001:
                cr.save(); cr.translate(base, GY - 10 - N * bh - 60); cr.scale(ks, ks)
                items.draw("star", cr, 190); cr.restore()
        cr.restore()
        hop_p = (50 * abs(math.sin(T * 8))) if (t0 <= t < te) else 0
        if done:
            hop_p = max(0.0, 60 * abs(math.sin((t - te) * 6))) if t < te + 3 else 0
        peb(cr, 520, GY, 1.25, T, "cheer" if (done or t0 <= t < te) else "idle", "up" if (done or t0 <= t < te) else "side", jump=hop_p)
        msto(cr, 1420, GY + 10, 0.42, T, "happy" if (done or t0 <= t < te) else "smile", hop_p * 0.8)
        if done:
            R.confetti(cr, t, te + 0.1, 960, 300, n=80, seed=N + 9, spread=1100)
    return Round("tower", dur, draw, ev)


GAMES = [
    dict(id="hide", title=("HIDE AND", "SEEK!"), emblem="bush", chapter="Hide and Seek"),
    dict(id="ball", title=("PASS THE", "BALL!"), emblem="ball", chapter="Pass the Ball"),
    dict(id="dance", title=("COPY THE", "DANCE!"), emblem="star", chapter="Copy the Dance"),
    dict(id="balloon", title=("POP THE", "BALLOONS!"), emblem="balloon", chapter="Pop the Balloons"),
    dict(id="cups", title=("WHERE'S", "THE BALL?"), emblem="cup", chapter="Where's the Ball?"),
    dict(id="tower", title=("BUILD A", "TOWER!"), emblem="block", chapter="Build a Tower"),
]


def make_rounds(gid, rng):
    counts = lambda: (rng.randint(3, 4), 5, rng.randint(6, 7), rng.randint(8, 9))
    if gid == "hide":
        return [hide_round(rng) for _ in range(5)]
    if gid == "ball":
        return [ball_round(rng, N) for N in counts()]
    if gid == "dance":
        return [dance_round(rng, L) for L in (3, 4, 5, 6)]
    if gid == "balloon":
        return [balloon_round(rng, N) for N in counts()]
    if gid == "cups":
        return [cups_round(rng, 4, 0.85), cups_round(rng, 6, 0.6), cups_round(rng, 8, 0.45), cups_round(rng, 10, 0.4)]
    return [tower_round(rng, N) for N in counts()]


def setup(n):
    EP["n"] = n
    rng = random.Random(1299709 * n + 23)
    order = list(range(6)); rng.shuffle(order)
    ROUNDS[:] = []
    for gi in order:
        g = GAMES[gi]
        ROUNDS.append((g, make_rounds(g["id"], random.Random(rng.randrange(1 << 30)))))


# ---------------------------------------------------------------- title, intro, outro
def logo(cr, x, y, k=1.0):
    cr.save(); cr.translate(x, y); cr.scale(k, k)
    R.text(cr, "PEBBLE & MSTO", 0, -60, 100, hexc("#FF9A2E"), outline=NAVY, ow=16, rot=-0.03)
    R.text(cr, "PLAYTIME!", 0, 70, 130, hexc("#FF4D6D"), outline=NAVY, ow=18, rot=0.03)
    cr.restore()


def intro(cr, t, start, register):
    background(cr, start + t)
    out = R.in_back((t - INTRO_LEN + 0.45) / 0.45) if t > INTRO_LEN - 0.45 else 0
    k1 = R.popk(t, 0.1, 0.4) * (1 - out)
    if k1 > 0.001:
        cr.save(); cr.translate(960, 330); cr.scale(k1, k1); logo(cr, 0, 0); cr.restore()
    if t > 0.6:
        pt = t - 0.6
        yy = 850 - 450 * (1 - R.out_cubic(pt / 0.35)) if pt < 0.35 else 850
        hop = abs(math.sin(t * 5)) * 30 if t > 1.5 else 0
        peb(cr, 660, yy + out * 600, 1.5, start + t, "cheer" if 1.0 < t < 2.4 else "idle", "wave", jump=hop, wave=t * 9)
    if t > 1.1:
        pt = t - 1.1
        dx = 600 * (1 - R.out_cubic(pt / 0.5)) if pt < 0.5 else 0
        msto(cr, 1300 + dx, 860 + out * 600, 0.46, start + t, "happy" if t > 1.8 else "smile", abs(math.sin(t * 5.5)) * 26 if t > 1.9 else 0)
    if register:
        R.sfx(start + 0.1, "pop_big", 0.7, 0.0); R.sfx(start + 0.1, "thump", 0.8, 0.0)
        R.sfx(start + 0.6, "boing", 0.4, -0.3); R.sfx(start + 0.9, "pop3", 0.7, 0.0)
        R.sfx(start + 1.0, "pebble_logo", 1.0, -0.3); R.sfx(start + 1.15, "whoosh", 0.5, 0.4)
        R.sfx(start + 1.9, "pebble_giggle", 0.7, 0.3)
        R.sfx(start + 1.4, "msto_logo", 1.0, 0.4); R.sfx(start + 2.5, "msto_giggle", 0.7, 0.4)
        R.sfx(start + INTRO_LEN - 0.5, "whoosh_out", 0.6, 0.0)


def title_scene(gi, g):
    def fn(cr, t, start, register):
        background(cr, start + t)
        out = R.in_back((t - TITLE_LEN + 0.4) / 0.4) if t > TITLE_LEN - 0.4 else 0
        cr.save(); cr.translate(960, 150); kk = max(0.001, R.popk(t, 0.05, 0.3) * (1 - out)); cr.scale(kk, kk)
        R.rrect(cr, -180, -45, 360, 90, 45); cr.set_source_rgb(*NAVY); cr.fill()
        R.text(cr, "GAME %d" % gi, 0, 0, 56, WHITE)
        cr.restore()
        R.text(cr, g["title"][0], 960, 400, 150, NAVY, scale=R.popk(t, 0.2, 0.4) * (1 - out))
        R.text(cr, g["title"][1], 960, 570, 190, hexc("#FF4D6D"), outline=NAVY, ow=20, scale=R.popk(t, 0.45, 0.4) * (1 - out), rot=-0.03)
        k = R.popk(t, 0.7, 0.4) * (1 - out)
        if k > 0.001:
            cr.save(); cr.translate(960, 790); cr.scale(k, k)
            e = g["emblem"]
            if e == "bush":
                prop_bush(cr, 0, 90, 0.8)
            elif e == "ball":
                ball(cr, 0, 0, 90, t * 4)
            elif e == "star":
                items.draw("star", cr, 230)
            elif e == "balloon":
                balloon(cr, 0, 0, 80, "#FF4D5E")
            elif e == "cup":
                cup(cr, 0, 110, "#3D9BFF", 190, 220)
            else:
                block(cr, 0, 30, 200, 78, "#FFC233"); block(cr, 8, -48, 200, 78, "#FF4D5E")
            cr.restore()
        peb(cr, 330, GY + 20, 1.2, start + t, "cheer", "up", jump=abs(math.sin(t * 5)) * 40)
        msto(cr, 1600, GY + 30, 0.4, start + t, "happy", abs(math.sin(t * 5 + 1)) * 36)
        if register:
            R.sfx(start + 0.05, "whoosh", 0.6, 0.0); R.sfx(start + 0.2, "pop2", 0.7, -0.3)
            R.sfx(start + 0.45, "thump", 0.8, 0.0); R.sfx(start + 0.45, "pop_big", 0.6, 0.0)
            R.sfx(start + 0.7, "ding", 0.6, 0.0); R.sfx(start + 0.9, "pebble_giggle", 0.7, 0.3)
            R.sfx(start + 0.5, "msto_yip", 0.8, 0.4); R.sfx(start + 1.3, "msto_yay", 0.7, 0.4)
            R.sfx(start + TITLE_LEN - 0.4, "whoosh_out", 0.5, 0.0)
    return ("title%d" % gi, TITLE_LEN, fn)


def outro(cr, t, start, register):
    background(cr, start + t)
    k = R.popk(t, 0.05, 0.4)
    R.text(cr, "GREAT PLAYING!", 960, 250, 160, hexc("#FF4D6D"), outline=WHITE, ow=24, scale=k, rot=-0.03)
    R.text(cr, "See you next Wednesday!", 960, 420, 80, NAVY, scale=R.popk(t, 0.6))
    R.text(cr, "A new Puzzle Short every day", 960, 530, 52, hexc("#5A6B7B"), scale=R.popk(t, 2.4))
    b = abs(math.sin(t * 4.0)) * 40 if t > 0.8 else 0
    peb(cr, 640, GY, 1.4, start + t, "cheer" if t > 0.8 else "idle", "up" if t > 0.8 else "wave", jump=b, wave=t * 9)
    msto(cr, 1300, GY + 10, 0.46, start + t, "happy", abs(math.sin(t * 4.0 + 1.0)) * 36 if t > 0.8 else 0)
    R.confetti(cr, t, 0.8, 960, 260, n=90, seed=7, spread=1200)
    if register:
        R.sfx(start + 0.05, "pop_big", 0.7, 0.0)
        R.sfx(start + 0.8, "ding2", 0.9, 0.0); R.sfx(start + 0.85, "sparkle2", 0.7, 0.0)
        R.sfx(start + 0.9, "pebble_giggle", 0.9, -0.3); R.sfx(start + 1.6, "pebble_yay", 0.9, 0.3)
        R.sfx(start + 1.2, "msto_yay", 0.9, 0.4); R.sfx(start + 2.8, "msto_giggle", 0.8, 0.4); R.sfx(start + 3.9, "msto_logo", 0.9, 0.4)
        R.sfx(start + 2.4, "pop3", 0.6, 0.0); R.sfx(start + 3.4, "pebble_logo", 0.9, 0.0)


def round_scene(name, rd):
    def fn(cr, t, start, register):
        if register:
            for tt, nm, g, p in rd.ev:
                R.sfx(start + tt, nm, g, p)
        rd.draw(cr, t, start)
    return (name, rd.dur + 0.3, fn)   # a short pause at the end of every round


def build_scenes():
    R.DRAW_BG = False
    scenes = [("intro", INTRO_LEN, intro)]
    for gi, (g, rounds) in enumerate(ROUNDS, 1):
        scenes.append(title_scene(gi, g))
        for ri, rd in enumerate(rounds, 1):
            scenes.append(round_scene("g%d_%s%d" % (gi, rd.name, ri), rd))
    scenes.append(("outro", OUTRO_LEN, outro))
    return scenes


def register_all(scenes):
    return R.register_all(scenes)


def still(time_abs, path):
    scenes = build_scenes(); start = 0.0
    for name, dur, fn in scenes:
        if time_abs < start + dur:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            fn(cairo.Context(surf), time_abs - start, start, False)
            surf.write_to_png(path); return name
        start += dur


# ---------------------------------------------------------------- YouTube text
TITLES = [
    "Pebble and Msto Play Together! 🎈 Hide and Seek, Dance & Games for Kids #{n} | Puzzle Pebbles",
    "Playtime with Pebble and Msto 🦊 Fun Games for Kids, No Talking #{n} | Puzzle Pebbles",
    "Let's Play! 🎈 Pebble and Msto Games: Hide and Seek, Balloons & More #{n} | Puzzle Pebbles",
    "Pebble and Msto Playtime 🧸 Count, Dance and Find the Ball #{n} | Puzzle Pebbles",
]


def _fmt(sec):
    sec = int(sec)
    return "%d:%02d" % (sec // 60, sec % 60)


def metadata(n):
    setup(n)
    scenes = build_scenes()
    starts, t = {}, 0.0
    for name, dur, _ in scenes:
        starts[name] = t; t += dur
    total = t
    chapters = ["0:00 Let's play!"]
    for gi, (g, rounds) in enumerate(ROUNDS, 1):
        chapters.append("%s %s" % (_fmt(starts["title%d" % gi]), g["chapter"]))
    chapters.append("%s Great playing!" % _fmt(starts["outro"]))
    title = TITLES[(n - 1) % len(TITLES)].format(n=n)
    desc = [f"Playtime #{n}: Pebble and Msto the fox play six games together: " + ", ".join(g["chapter"].lower() for g, _ in ROUNDS) + ".", "",
            "Count along, copy the dance moves and guess where the ball is. No talking and no music, just playful sounds. Made for kids ages 3 to 8.",
            "Pause any time to play along.", ""] + chapters + [
            "", "New Playtime every Wednesday, a Puzzle Marathon every Saturday and a new puzzle Short every day on Puzzle Pebbles.", "",
            "#kidsgames #hideandseek #playtime #counting #cartoonsforkids"]
    tags = ["kids games", "hide and seek for kids", "games for kids", "pebble and msto", "playtime for kids", "counting for kids",
            "copy the dance", "cups game for kids", "balloon pop for kids", "no talking videos for kids", "calm videos for toddlers",
            "preschool learning", "kindergarten games", "puzzle pebbles", "pebble"]
    return dict(series="playtime", episode=n, title=title[:100], description="\n".join(desc), tags=tags,
                seconds=round(total, 1), levels=sum(len(r) for _, r in ROUNDS))
