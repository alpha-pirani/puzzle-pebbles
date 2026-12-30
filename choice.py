"""What Should Pebble Do?: Shorts about being kind and helpful. Pebble and Msto are in a small everyday moment,
the viewer picks one of two pictures, then sees the kind choice happen. No voice and no music: pictures tell it all."""
import math
import random

import cairocffi as cairo

import marathon as M
import pics
import render as R

hexc, NAVY, WHITE, GREEN = R.hexc, R.NAVY, R.WHITE, R.GREEN
SX, SY, SW, SH = 60, 440, 960, 610        # the scene
FLOOR = SY + SH - 70
CY, CW, CH = 1090, 465, 390               # the two answer cards
SETUP, THINK, SHOW = 2.0, 3.0, 3.0
ROUND = SETUP + THINK + SHOW
BGS = [("#7ED0FF", "#2F9BF0"), ("#FFA9C6", "#F0588F"), ("#C3A6FF", "#7E57EA"), ("#FFDA6B", "#FFA51F"), ("#9BE89A", "#35B45E")]


def pebble(cr, x, s, t, mood, look=(0, 0), arms="side", hop=0):
    R.pebble2(cr, x, FLOOR - 85 * s - hop, s, t + 1, mood, look, arms, 0.0, wave=t * 7)


def msto(cr, x, s, t, mood, hop=0):
    M.msto(cr, x, FLOOR - 335 * s, s, mood, t, hop)


def hearts(cr, t, t0, x, y):
    for i in range(6):
        u = t - t0 - i * .16
        if 0 < u < 1.7:
            a = min(1, u * 5) * min(1, (1.7 - u) * 2.5); s = 26 + 9 * (i % 3)
            cr.save(); cr.translate(x + (0, -150, 60, -70, 110, -200)[i] + 16 * math.sin(u * 5 + i), y - u * 130); cr.scale(s / 30, s / 30)
            cr.new_path(); cr.move_to(0, 24); cr.curve_to(-46, -8, -26, -36, 0, -14); cr.curve_to(26, -36, 46, -8, 0, 24)
            cr.set_source_rgba(1, .3, .43, a); cr.fill(); cr.restore()


def room(cr, wall="#FFE9C9", floor="#E9B983"):
    cr.set_source_rgb(*hexc(wall)); cr.rectangle(SX, SY, SW, SH); cr.fill()
    cr.set_source_rgba(1, 1, 1, .35)
    for i in range(0, SW, 96):
        cr.rectangle(SX + i, SY, 44, SH); cr.fill()
    cr.set_source_rgb(*hexc(floor)); cr.rectangle(SX, FLOOR - 70, SW, 200); cr.fill()
    cr.set_source_rgba(.35, .18, .05, .16); cr.rectangle(SX, FLOOR - 70, SW, 10); cr.fill()
    # window
    cr.set_source_rgb(1, 1, 1); R.rrect(cr, SX + 130, SY + 50, 220, 190, 24); cr.fill()
    cr.set_source_rgb(*hexc("#A9DEFF")); R.rrect(cr, SX + 144, SY + 64, 192, 162, 14); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.rectangle(SX + 234, SY + 64, 12, 162); cr.rectangle(SX + 144, SY + 139, 192, 12); cr.fill()


def fly(cr, k, size, a, b, u, lift=170):
    u = R.in_out(R.clamp(u)); x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u - lift * math.sin(u * math.pi)
    pics.draw(cr, k, size, x, y, .0 if u in (0, 1) else u * 6.28)


# ---------------------------------------------------------------- the moments: u is the time since the answer (below 0 = not yet)
def share(cr, t, u):
    room(cr)
    ok = u > .75; hop = 46 * abs(math.sin((u - .8) * 5)) if .8 < u < 2.1 else 0
    pebble(cr, SX + 260, 1.42, t, "cheer" if ok else "think", (.7, .1), "side", hop)
    msto(cr, SX + 735, .50, t + 1, "happy" if ok else "sad", hop)
    y = FLOOR - 40
    pics.draw(cr, "cookie", 130, SX + 200, y)
    fly(cr, "cookie", 130, (SX + 330, y), (SX + 620, y), u / .75 if u > 0 else 0)
    if u < 0:
        bubble(cr, SX + 530, SY + 120, lambda: pics.draw(cr, "cookie", 96, SX + 530, SY + 120), t)
    hearts(cr, u, .8, SX + 480, SY + 360)


def bubble(cr, x, y, fn, t):
    k = R.popk(t, .5, .35)
    if k <= 0:
        return
    cr.save(); cr.translate(x, y); cr.scale(k, k); cr.translate(-x, -y); cr.set_source_rgb(1, 1, 1)
    for bx, by, r in ((x, y, 82), (x + 84, y + 62, 18), (x + 118, y + 82, 11)):
        cr.new_path(); cr.arc(bx, by, r, 0, 7); cr.fill()
    if k > .4:
        fn()
    cr.restore()


TOYS = [("teddy-bear", 165, 330, -20), ("soccer-ball", 120, 470, 20), ("yo-yo", 110, 585, -5), ("kite", 150, 700, 10)]


def tidy(cr, t, u):
    room(cr, "#D9F3E4", "#C9A27C")
    ok = u > 1.35; hop = 46 * abs(math.sin((u - 1.4) * 5)) if 1.4 < u < 2.6 else 0
    msto(cr, SX + 805, .44, t + 1, "happy" if ok else "think", hop)
    pebble(cr, SX + 165, 1.2, t, "cheer" if ok else "think", (.7, .2), "side", hop)
    bx, by = SX + 480, FLOOR - 95
    for i, (k, s, x, dy) in enumerate(TOYS):
        v = (u - i * .22) / .6 if u > 0 else 0
        if v < 1 and v > 0:
            fly(cr, k, s * (1 - .35 * R.clamp(v)), (SX + x, FLOOR - 30 + dy), (bx, by - 30), v, 260)
    if u > 0:
        k = R.popk(u, 0, .3); pics.draw(cr, "basket", 330 * k, bx, by)
        if u > .8:
            for i, (n, s, x, dy) in enumerate(TOYS):
                if u > i * .22 + .6:
                    cr.save(); cr.rectangle(bx - 170, by - 260, 340, 262); cr.clip(); pics.draw(cr, n, s * .72, bx - 78 + i * 52, by - 38, (i - 1.5) * .2); cr.restore()
    else:
        for i, (k, s, x, dy) in enumerate(TOYS):
            z = R.popk(t, .1 + i * .1, .3); pics.draw(cr, k, s * z, SX + x, FLOOR - 30 + dy, (-.5, 0, .6, .9)[i])
    hearts(cr, u, 1.4, SX + 480, SY + 300)


def rain(cr, t, u):
    g = cairo.LinearGradient(0, SY, 0, SY + SH); g.add_color_stop_rgb(0, *hexc("#8FB3CF")); g.add_color_stop_rgb(1, *hexc("#D5E6EE"))
    cr.set_source(g); cr.rectangle(SX, SY, SW, SH); cr.fill()
    cr.set_source_rgb(*hexc("#86C97A")); cr.rectangle(SX, FLOOR - 60, SW, 200); cr.fill()
    for i, x in enumerate((130, 480, 830)):
        pics.draw(cr, "cloud", 300, SX + x + 14 * math.sin(t + i), SY + 50)
    ok = u > .7
    v = R.in_out(R.clamp(u / .7)) if u > 0 else 0
    px = SX + 230 + 105 * v; ux, uy = SX + 290 + 200 * v, SY + 250
    mx = SX + 760 - 110 * v
    cr.set_source_rgba(.25, .5, .85, .75); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    r = random.Random(4); w = 190 + 130 * v
    for i in range(80):
        x = SX + r.uniform(0, SW); y = SY + 90 + (r.uniform(0, 500) + t * 780) % 500
        if abs(x - ux) < w and y > uy - 20:
            continue
        cr.new_path(); cr.move_to(x, y); cr.line_to(x - 5, y + 26); cr.stroke()
    pics.draw(cr, "umbrella", 400 + 190 * v, ux, uy + 10 + 5 * v)
    msto(cr, mx, .44, t + 1, "happy" if ok else "sad")
    pebble(cr, px, 1.2, t, "cheer" if ok else "think", (.7, .1))
    hearts(cr, u, .8, SX + 500, SY + 420)


def c_share(cr, x, y, t):
    R.pebble2(cr, x - 105, y + 15, .74, t, "cheer", (0, 0), "side", 0.0, shadow=False); M.msto(cr, x + 112, y - 8, .235, "happy", 1)
    pics.draw(cr, "cookie", 78, x - 105, y + 95); pics.draw(cr, "cookie", 78, x + 105, y + 95)


def c_alone(cr, x, y, t):
    M.msto(cr, x + 130, y - 8, .215, "sad", 1); R.pebble2(cr, x - 80, y + 15, .82, t, "cheer", (0, 0), "side", 0.0, shadow=False)
    pics.draw(cr, "cookie", 78, x - 125, y + 95); pics.draw(cr, "cookie", 78, x - 40, y + 95)


def c_tidy(cr, x, y, t):
    for i, (n, s, _, _) in enumerate(TOYS):
        pics.draw(cr, n, s * .62, x - 66 + i * 44, y - 42, (i - 1.5) * .2)
    pics.draw(cr, "basket", 265, x, y + 22)


def c_mess(cr, x, y, t):
    for (n, s, _, _), (dx, dy, r) in zip(TOYS, ((-105, -45, -.5), (90, 70, 0), (-60, 80, .6), (95, -55, .9))):
        pics.draw(cr, n, s * .85, x + dx, y + dy, r)


def _drops(cr, xs, y0, y1):
    cr.set_source_rgba(.25, .5, .85, .8); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, x in enumerate(xs):
        for y in range(int(y0) + i % 2 * 26, int(y1), 52):
            cr.new_path(); cr.move_to(x, y); cr.line_to(x - 3, y + 18); cr.stroke()


def c_under(cr, x, y, t):
    pics.draw(cr, "umbrella", 300, x, y - 12)
    M.msto(cr, x + 88, y + 45, .19, "happy", 1); R.pebble2(cr, x - 80, y + 60, .60, t, "cheer", (0, 0), "side", 0.0, shadow=False)
    _drops(cr, (x - 190, x - 172, x + 176, x + 194), y - 120, y + 120)


def c_wet(cr, x, y, t):
    _drops(cr, range(int(x) + 50, int(x) + 200, 26), y - 130, y - 30); pics.draw(cr, "umbrella", 230, x - 70, y - 12); M.msto(cr, x + 125, y + 45, .19, "sad", 1)
    R.pebble2(cr, x - 105, y + 60, .60, t, "cheer", (0, 0), "side", 0.0, shadow=False)


# ---------------------------------------------------------------- the other moments are written as data in stories.py
def place(cr, kind, t):
    if kind == "room":
        room(cr)
    elif kind == "green":
        room(cr, "#D9F3E4", "#C9A27C")
    elif kind == "bath":
        room(cr, "#CDEFFB", "#A9CBE0")
        cr.set_source_rgba(1, 1, 1, .5); cr.set_line_width(4)
        for x in range(0, SW, 80):
            cr.move_to(SX + x, SY + 300); cr.line_to(SX + x, FLOOR - 70)
        for y in range(300, SH - 140, 60):
            cr.move_to(SX, SY + y); cr.line_to(SX + SW, SY + y)
        cr.stroke()
    elif kind == "night":
        cr.set_source_rgb(*hexc("#39407E")); cr.rectangle(SX, SY, SW, SH); cr.fill()
        cr.set_source_rgb(*hexc("#6A5AA8")); cr.rectangle(SX, FLOOR - 70, SW, 200); cr.fill()
        cr.set_source_rgb(*hexc("#1B2050")); R.rrect(cr, SX + 120, SY + 50, 230, 200, 24); cr.fill()
        pics.draw(cr, "crescent-moon", 100, SX + 270, SY + 130)
        cr.set_source_rgb(1, .95, .6)
        for a, b in ((160, 100), (200, 180), (165, 215)):
            cr.new_path(); cr.arc(SX + a, SY + b, 4 + 2 * math.sin(t * 3 + a), 0, 7); cr.fill()
    else:       # outdoors: park, snow, street
        top, low, ground = dict(park=("#8FD6FF", "#E4F7FF", "#7FCB6B"), snow=("#A9C6EA", "#EAF3FF", "#F7FBFF"), street=("#8FD6FF", "#E4F7FF", "#7FCB6B"))[kind]
        g = cairo.LinearGradient(0, SY, 0, SY + SH); g.add_color_stop_rgb(0, *hexc(top)); g.add_color_stop_rgb(1, *hexc(low))
        cr.set_source(g); cr.rectangle(SX, SY, SW, SH); cr.fill()
        if kind == "snow":
            pics.draw(cr, "evergreen-tree", 330, SX + 110, FLOOR - 200); pics.draw(cr, "evergreen-tree", 260, SX + 880, FLOOR - 170)
        else:
            pics.draw(cr, "sun", 150, SX + 120, SY + 100); pics.draw(cr, "cloud", 210, SX + 780 + 16 * math.sin(t * .8), SY + 90)
        cr.set_source_rgb(*hexc(ground)); cr.rectangle(SX, FLOOR - 70, SW, 200); cr.fill()
        if kind == "street":
            cr.set_source_rgb(*hexc("#5B6472")); cr.rectangle(SX + 390, FLOOR - 70, 420, 200); cr.fill(); cr.set_source_rgb(1, 1, 1)
            for k in range(5):
                cr.rectangle(SX + 408, FLOOR - 58 + k * 40, 384, 20)
            cr.fill()
        if kind == "snow":
            r = random.Random(2); cr.set_source_rgb(1, 1, 1)
            for i in range(50):
                cr.new_path(); cr.arc(SX + r.uniform(0, SW) + 12 * math.sin(t * 2 + i), SY + (r.uniform(0, SH) + t * 90) % SH, r.uniform(4, 9), 0, 7); cr.fill()


def items(cr, L, x, y, t):
    """A small picture made of ("P" or "M" or picture name, dx, dy, size, mood or turn)."""
    for e in L:
        k, dx, dy, s = e[:4]; o = e[4] if len(e) > 4 else None
        if k == "P":
            R.pebble2(cr, x + dx, y + dy, s, t, o or "cheer", (0, 0), "side", 0.0, shadow=False)
        elif k == "M":
            M.msto(cr, x + dx, y + dy, s, o or "happy", 1)
        elif k == "say":
            say(cr, x + dx, y + dy, s, o)
        elif k == "drops":
            _drops(cr, range(int(x + dx - s), int(x + dx + s), 30), y + dy - 60, y + dy + 60)
        elif k == "light":
            light(cr, x + dx, y + dy, s, o)
        else:
            pic(cr, k, s, x + dx, y + dy, o or 0)


def pic(cr, k, s, x, y, r=0):
    if k == "rescue-workers-helmet":      # without the chin strap, so it never covers a mouth
        cr.save(); cr.rectangle(x - s, y - s, 2 * s, s * 1.06); cr.clip(); pics.draw(cr, k, s, x, y, r); cr.restore()
    else:
        pics.draw(cr, k, s, x, y, r)


def say(cr, x, y, size, words):
    """A speech bubble with short words, or a heart."""
    cr.select_font_face(R.FONT, 0, 1); cr.set_font_size(size); w = max(size * 1.6, cr.text_extents(words)[2] + size)
    cr.set_source_rgb(1, 1, 1); R.rrect(cr, x - w / 2, y - size * .85, w, size * 1.7, size * .8); cr.fill_preserve()
    cr.set_source_rgb(*NAVY); cr.set_line_width(5); cr.stroke()
    R.text(cr, words, x, y + 2, size, hexc("#FF4D6D"))


def light(cr, x, y, s, col):
    cr.set_source_rgb(*hexc("#5B6472")); cr.rectangle(x - 7 * s, y, 14 * s, 330 * s); cr.fill()
    cr.set_source_rgb(*NAVY); R.rrect(cr, x - 42 * s, y - 84 * s, 84 * s, 168 * s, 24 * s); cr.fill()
    for dy, c, on in ((-38, "#FF3B4E", col == "red"), (38, "#22C55E", col == "green")):
        cr.new_path(); cr.arc(x, y + dy * s, 30 * s, 0, 7); cr.set_source_rgba(*hexc(c), 1 if on else .22); cr.fill()


def act(cr, S, t, u):
    """Play a moment from stories.py. u is the time since the answer."""
    place(cr, S["place"], t)
    hit = S.get("hit", .8); ok = u > hit
    hop = 46 * abs(math.sin((u - hit) * 5)) if S.get("hop", 1) and hit < u < hit + 1.25 else 0
    v = R.in_out(R.clamp(u / .7)) if u > 0 else 0

    def props(front):
        for p in S.get("props", ()):
            if p.get("front", 0) != front:
                continue
            at, d, x, y, s, r = p.get("at", 0), p.get("d", .7), p["x"], p.get("y", -40), p["s"], p.get("r", 0)
            w = R.clamp((u - at) / d) if u > at else 0
            if p.get("only") == "before":
                if u > at:
                    continue
                s *= max(0, R.popk(t, .1, .3))
            elif p.get("only") == "after":
                if u <= at:
                    continue
                s *= R.popk(u, at, .3)
            if "to" in p and w > 0:
                x2, y2 = p["to"][:2]; s2 = p["to"][2] if len(p["to"]) > 2 else s; r2 = p["to"][3] if len(p["to"]) > 3 else 0; q = R.in_out(w)
                x, y, s, r = x + (x2 - x) * q, y + (y2 - y) * q - p.get("lift", 150) * math.sin(q * math.pi), s + (s2 - s) * q, r + (r2 + p.get("spin", 0) - r) * q
            if p.get("wig") and w >= 1 and u < 2.6:
                x += 16 * math.sin(u * 22)
            if s > 0:
                if p["k"] == "say":
                    say(cr, SX + x, FLOOR + y, s, p["w"])
                elif p["k"] == "light":
                    light(cr, SX + x, FLOOR + y, s, "green" if ok else "red")
                elif p["k"] == "puddle":
                    cr.save(); cr.translate(SX + x, FLOOR + y); k = 1 - w; cr.scale(s * k + .01, s * .2 * k + .01); cr.new_path(); cr.arc(0, 0, 1, 0, 7); cr.restore()
                    cr.set_source_rgb(1, 1, 1); cr.fill()
                elif p["k"] == "steam":
                    for i in range(3):
                        cr.new_path(); a = (t * .7 + i * .33) % 1; cr.arc(SX + x + (i - 1) * 34 + 8 * math.sin(t * 4 + i), FLOOR + y - a * 110, 13 + 9 * a, 0, 7); cr.set_source_rgba(1, 1, 1, .75 * (1 - a)); cr.fill()
                elif p["k"] == "mud":
                    if u < at + d:
                        cr.set_source_rgba(.42, .26, .13, .85 * (1 - w))
                        for a, b, c in ((-70, -60, 17), (-30, -25, 12), (62, -50, 19), (30, -18, 11), (84, -95, 10)):
                            cr.new_path(); cr.arc(SX + x + a, FLOOR + y + b, c, 0, 7); cr.fill()
                elif p["k"] == "zzz":
                    for i in range(3):
                        a = (t * .5 + i * .33) % 1; R.text(cr, "Z", SX + x + a * 60, FLOOR + y - a * 120, 34 + 26 * a, WHITE, outline=NAVY, ow=9, alpha=1 - a * .8)
                else:
                    pic(cr, p["k"], s, SX + x, FLOOR + y, r)
    props(-1)
    if S.get("M"):
        x, s, mood = S["M"][:3]; x += (S.get("mto", x) - x) * v
        end = S.get("mend", "happy"); msto(cr, SX + x, s, t + 1, end if ok else mood, hop if end == "happy" and mood != "happy" else 0)
    if S.get("P"):
        x, s, mood = S["P"][:3]; look = S["P"][3] if len(S["P"]) > 3 else (.6, .1); x += (S.get("pto", x) - x) * v
        pebble(cr, SX + x, s, t, "cheer" if ok else mood, look, "side", hop)
    props(0); props(1)
    if S.get("want") and u < 0:
        bx, by = S.get("wantat", (530, 120)); bubble(cr, SX + bx, SY + by, lambda: pics.draw(cr, S["want"], 96, SX + bx, SY + by), t)
    hearts(cr, u, hit, SX + 480, SY + 265)


def _setup_story(S):
    good, bad = S["good"], S["bad"]
    return (lambda cr, t, u: act(cr, S, t, u), lambda cr, x, y, t: items(cr, good[1], x, y, t), good[0],
            lambda cr, x, y, t: items(cr, bad[1], x, y, t), bad[0], S["lesson"], S.get("gasp", 1))


HAND = {"share": (share, c_share, "SHARE", c_alone, "EAT ALL", "SHARING IS KIND!", 1),
        "tidy": (tidy, c_tidy, "TIDY UP", c_mess, "LEAVE IT", "TIDY UP TIME!", 0),
        "rain": (rain, c_under, "HELP", c_wet, "WALK AWAY", "HELP A FRIEND!", 1)}
STORIES, EP = [], {"n": 1, "ids": []}


def plan(n):
    """Three moments: a kind one, a good habit, and a safe one or another kind one. The first 8 episodes use every
    moment once; after that they meet in new groups, with the right answer on other sides."""
    import stories as St
    K, H, X = St.KIND, St.HABIT, St.THIRD
    r, i = divmod(n - 1, 8)
    ids = [K[(i + 3 * r) % 8], H[(i + 5 * r) % 8], X[(i + r) % 8]]
    rng = random.Random(7919 * n)
    sides = [rng.random() < .5 for _ in ids]
    if len(set(sides)) == 1:
        sides[rng.randrange(3)] ^= True
    return ids, [int(x) for x in sides], (n - 1) % len(BGS)


def setup(n):
    import stories as St
    ids, sides, c = plan(n)
    EP.update(n=n, ids=ids, c=c)
    STORIES[:] = []
    for k, side in zip(ids, sides):
        a = HAND.get(k) or _setup_story(St.S[k])
        STORIES.append(a[:5] + (side,) + a[5:])


def card(cr, i, j, x, y, t, start, setup_t, tr, k=1.0):
    """Answer j (0 or 1) of moment i, centred on (x, y)."""
    _, good, gw, bad, bw, side, _, _ = STORIES[i]
    right, found = j == side, t >= tr; z = R.popk(t, setup_t - .55 + j * .2, .35)
    if z <= 0:
        return
    sc = k * z * (1 + .05 * R.popk(t, tr, .35) if found and right else .92 if found else 1 + .015 * math.sin((start + t) * 4 + j * 3))
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    if found and not right:
        cr.push_group()
    if found and right:
        cr.set_source_rgb(*GREEN); R.rrect(cr, -CW / 2 - 14, -CH / 2 - 14, CW + 28, CH + 28, 68); cr.fill()
    cr.set_source_rgba(.05, .1, .25, .2); R.rrect(cr, -CW / 2, -CH / 2 + 12, CW, CH, 56); cr.fill()
    cr.set_source_rgb(1, 1, 1); R.rrect(cr, -CW / 2, -CH / 2, CW, CH, 56); cr.fill()
    if z > .3:
        (good if right else bad)(cr, 0, -42, start + t)
    cr.set_source_rgb(*hexc("#3D9BFF" if j == 0 else "#FF8A1F")); R.rrect(cr, -CW / 2 + 24, CH / 2 - 92, CW - 48, 74, 37); cr.fill()
    w = gw if right else bw; cr.select_font_face(R.FONT, 0, 1); cr.set_font_size(54)
    R.text(cr, w, 0, CH / 2 - 54, min(54, 54 * 370 / cr.text_extents(w)[2]), WHITE)
    if found and not right:
        cr.pop_group_to_source(); cr.paint_with_alpha(.45)
    cr.restore()


def draw_round(cr, i, t, start, register):
    scene, lesson, gasp = STORIES[i][0], STORIES[i][6], STORIES[i][7]; tr = SETUP + THINK
    if register:
        R.sfx(start, "whoosh", .5, .3)
        R.sfx(start + .5, "pebble_hmm", .8, -.3)
        if gasp:
            R.sfx(start + .9, "msto_gasp", .7, .3)
        R.sfx(start + 1.45, "pop_big", .5, -.3); R.sfx(start + 1.65, "pop_big", .5, .3)
        for k in range(3):
            R.sfx(start + SETUP + k, "tick_hi" if k == 2 else "tick", .5)
        R.sfx(start + tr, "ding", .8); R.sfx(start + tr + .03, "sparkle", .5); R.sfx(start + tr + .2, "whoosh", .5)
        R.sfx(start + tr + .8, "pebble_yay", .85, -.3); R.sfx(start + tr + 1.7, "msto_yay", .8, .3)
        return
    found = t >= tr; a, b = BGS[(i + EP["c"]) % len(BGS)]
    g = cairo.RadialGradient(540, 760, 80, 540, 760, 1250); g.add_color_stop_rgb(0, *hexc(a)); g.add_color_stop_rgb(1, *hexc(b)); cr.set_source(g); cr.paint()
    cr.save(); cr.translate(540, 760); cr.rotate((start + t) * .06); cr.set_source_rgba(1, 1, 1, .10)
    for k in range(12):
        cr.move_to(0, 0); cr.arc(0, 0, 1700, k * math.pi / 6, k * math.pi / 6 + math.pi / 12); cr.close_path(); cr.fill()
    cr.restore()
    if found:
        k = R.popk(t, tr + .1, .35)
        cr.select_font_face(R.FONT, 0, 1); cr.set_font_size(130); sz = min(130, 130 * 850 / cr.text_extents(lesson)[2])
        R.text(cr, lesson, 540, 330, sz, hexc("#FFE14D"), outline=NAVY, ow=30, scale=max(.01, k))
    else:
        R.text(cr, "WHAT SHOULD", 560, 255, 100, WHITE, outline=NAVY, ow=25)
        R.text(cr, "PEBBLE DO?", 540, 370, 138, hexc("#FFE14D"), outline=NAVY, ow=30)
    # the scene
    cr.set_source_rgba(.05, .1, .25, .22); R.rrect(cr, SX - 12, SY + 4, SW + 24, SH + 24, 70); cr.fill()
    cr.set_source_rgb(1, 1, 1); R.rrect(cr, SX - 12, SY - 12, SW + 24, SH + 24, 70); cr.fill()
    cr.save(); R.rrect(cr, SX, SY, SW, SH, 58); cr.clip(); scene(cr, t, t - tr); cr.restore()
    for j in (0, 1):
        card(cr, i, j, 540 + (j * 2 - 1) * (CW / 2 + 15), CY + CH / 2, t, start, SETUP, tr)
    # clock
    by = 1552
    if SETUP <= t < tr:
        p = R.clamp(1 - (t - SETUP) / THINK)
        cr.set_source_rgba(1, 1, 1, .5); R.rrect(cr, 330, by - 28, 620, 56, 28); cr.fill()
        if p > .03:
            cr.set_source_rgb(*hexc("#22C55E" if p > .66 else "#FFC233" if p > .33 else "#FF4D6D")); R.rrect(cr, 330, by - 28, max(56, 620 * p), 56, 28); cr.fill()
        cr.new_path(); cr.set_source_rgb(*NAVY); cr.arc(290, by, 66, 0, 7); cr.fill(); R.text(cr, str(max(1, math.ceil(p * 3))), 290, by, 86, WHITE)
    if found:
        R.confetti(cr, t, tr, 540, 1000, n=60, seed=i + 5, spread=900)


def draw_end(cr, t, start, register):
    if register:
        R.sfx(start, "whoosh", .5); R.sfx(start + .3, "pebble_giggle", .85); R.sfx(start + .1, "pop_big", .5)
        return
    R.background(cr, start + t)
    R.text(cr, "Did you pick", 540, 420, 118, NAVY, scale=max(.01, R.popk(t, .05))); R.text(cr, "the good ones?", 540, 560, 138, hexc("#FF4D6D"), outline=WHITE, ow=24, scale=max(.01, R.popk(t, .15)))
    R.pebble2(cr, 330, 1130 - 40 * abs(math.sin(t * 5)) * (t < 1.3), 2.0, start + t, "cheer", (.4, 0), "up", 0.0)
    M.msto(cr, 780, 1000, .68, "happy", start + t); hearts(cr, t, .3, 555, 860)


def build_scenes():
    sc = [("round%d" % i, ROUND, (lambda i: lambda cr, t, s, reg: draw_round(cr, i, t, s, reg))(i)) for i in range(len(STORIES))]
    return sc + [("end", 2.4, draw_end)]


register_all, render_scene = R.register_all, R.render_scene


def still(time_abs, path):
    start = 0.0
    for _, dur, fn in build_scenes():
        if time_abs < start + dur:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, R.W, R.H); cr = cairo.Context(s)
            fn(cr, time_abs - start, start, False); R.watermark(cr, R.W, R.H); s.write_to_png(path); return
        start += dur


# ---------------------------------------------------------------- YouTube text
TITLES = ["What Should Pebble Do? {e} {a}, {b} & {c} | Good Habits for Kids",
          "{a} or Not? {e} What Should Pebble Do? | Kindness and Manners for Kids",
          "Pick the Good One! {e} {a}, {b} & {c} | Good Choices for Kids"]


def metadata(n):
    import stories as St
    ids, _, _ = plan(n)
    names = [St.WORDS[k][0] for k in ids]; emo = "".join(St.WORDS[k][1] for k in ids)
    title = TITLES[(n - 1) % 3].format(e=emo, a=names[0], b=names[1], c=names[2]) + (" #%d" % n if n > 8 else "")
    if len(title) > 100:
        title = title.split(" | ")[0]
    desc = ["What should Pebble do? Look at the two pictures, pick the good choice in 3 seconds, and see what happens!", "",
            "In this one: " + ", ".join(St.WORDS[k][2] for k in ids) + ".", "",
            "Little stories with Pebble and Msto the fox that help kids learn kindness, good habits and staying safe.",
            "No talking and no music, just playful sounds. Made for kids ages 3 to 8.", "",
            "For grown-ups: pause and ask, \"What would you do?\"", "", "#shorts #goodhabits #kindnessforkids #kidslearning #preschool"]
    tags = ["what should pebble do", "good habits for kids", "kindness for kids", "manners for kids", "good choices for kids", "which one is right",
            "social skills for kids", "preschool learning", "kindergarten learning", "kids learning videos", "puzzle pebbles"] + [x.lower() for x in names]
    return dict(series="choice", episode=n, title=title[:100], description="\n".join(desc), tags=tags, levels=ids)
