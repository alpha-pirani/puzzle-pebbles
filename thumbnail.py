"""Custom thumbnails (1280x720 JPEG) for the long videos: Puzzle Marathon and Pebble and Msto Playtime.

  python3 thumbnail.py marathon 1 out/marathon-001.jpg     one thumbnail
  python3 thumbnail.py check 60                            test that 60 weeks in a row all look different

Style: one short question in a colored band (the key word in yellow), a few big pictures with a white sticker rim,
and Pebble or Msto. Every week the layout, the colors and the pictures change. The marathon shows pictures from
that episode's own puzzles, the playtime shows one of its games.
"""
import functools
import os
import random
import sys

import cairocffi as cairo
import cv2
import numpy as np

import count
import items
import pics
import playtime as P
import render as R
from art import NAVY, WHITE, arr, glow, hexc, msto, pattern, peb, rich, sticker, surf

W, H = 1920, 1080
SERIES = ("marathon", "playtime", "iq-quiz", "choice-long")
BAND = 218
# band color, its dark end, background light, background dark
THEMES = [("#FF4D6D", "#E02B50", "#3DB8FF", "#0B62D6"), ("#FF8A1F", "#F06A00", "#A07BFF", "#4B27C9"),
          ("#7A4DF2", "#5B2FD6", "#FFD84D", "#FF9A0D"), ("#12A85A", "#0B8A47", "#FF9AC0", "#E93F86"),
          ("#1F6BFF", "#0F4FD6", "#5FE08A", "#12A85A"), ("#E93F86", "#C92470", "#4FE3D8", "#0E9C9A")]
YEL, WHT = "#FFE14D", "#FFFFFF"


# ---------------------------------------------------------------- shared parts
def base(cr, th):
    glow(cr, W, H, THEMES[th][2], THEMES[th][3], 960, 660, 1150)
    pattern(cr, W, H, 0.10, 190, th + 2)


LABELS = []      # texts drawn after the picture: (function, x, y, mirrored with the picture or not)


def header(th, white, yellow):
    LABELS.append((lambda cr, x, y: band(cr, th, white, yellow), 0, 0, False))


def band(cr, th, white, yellow):
    """The question band across the top."""
    cr.set_source_rgba(0.03, 0.05, 0.2, 0.28); cr.rectangle(0, 0, W, BAND + 16); cr.fill()
    g = cairo.LinearGradient(0, 0, 0, BAND)
    g.add_color_stop_rgb(0, *hexc(THEMES[th][0])); g.add_color_stop_rgb(1, *hexc(THEMES[th][1]))
    cr.set_source(g); cr.rectangle(0, 0, W, BAND); cr.fill()
    rich(cr, [(white, WHT), (yellow, YEL)], 960, BAND / 2 + 2, 196, 1830, ow=0.15)


def st(cr, fn, edge=13):
    sticker(cr, W, H, fn, edge)


def big(c, kind, x, y, s, v="base", rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); items.draw(kind, c, s, v); c.restore()


def mark(x, y, t="?", r=70, col="#FFD93B", flip=True):
    LABELS.append((lambda cr, xx, yy: dot(cr, xx, yy, t, r, col), x, y, flip))


def dot(cr, x, y, t, r, col):
    for dy, rr, c, a in ((10, r + 10, (0.03, 0.05, 0.2), 0.3), (0, r + 10, WHITE, 1), (0, r, hexc(col), 1)):
        cr.new_path(); cr.set_source_rgba(*c, a); cr.arc(x, y + dy, rr, 0, 7); cr.fill()
    R.text(cr, t, x, y + 3, r * 1.45, NAVY)


def panel(cr, x, y, w, h, light, dark):
    cr.set_source_rgba(0.03, 0.05, 0.2, 0.28); R.rrect(cr, x - 12, y - 2, w + 24, h + 24, 56); cr.fill()
    cr.set_source_rgb(*WHITE); R.rrect(cr, x - 12, y - 12, w + 24, h + 24, 56); cr.fill()
    g = cairo.RadialGradient(x + w / 2, y + h / 2, 0, x + w / 2, y + h / 2, h * 0.75)
    g.add_color_stop_rgb(0, *hexc(light)); g.add_color_stop_rgb(1, *hexc(dark))
    R.rrect(cr, x, y, w, h, 44); cr.set_source(g); cr.fill()


# ---------------------------------------------------------------- Puzzle Marathon
LAYOUTS = ["solve", "odd_row", "how_many", "odd_grid", "count_the"]


@functools.lru_cache(None)
def puzzles(n):
    import marathon as M
    return M.plan(n)


def episode_pictures(n):
    """For episode n: (kind with one odd color, its odd place, a kind to count, how many), taken from its own puzzles
    and different from the pictures of the last three thumbnails."""
    used, out, levels = [], None, []
    for e in range(1, n + 1):
        levels = puzzles(e)
        avoid = [k for pair in used[-3:] for k in pair]
        o = [l for l in levels if l.get("odd_type") == "color"]
        c = [l for l in levels if l.get("objs") and 4 <= l["answer"] <= 6]
        a = next((l for l in o if l["kind"] not in avoid), o[0])
        b = next((l for l in c if l["kind"] not in avoid + [a["kind"]]), c[0])
        used.append((a["kind"], b["kind"])); out = (a["kind"], a["odd"], b["kind"], b["answer"])
    return out, len(levels)


def marathon(cr, n):
    (odd, at, many, k), total = episode_pictures(n)
    th, lay = (n - 1) % len(THEMES), LAYOUTS[(n - 1) % len(LAYOUTS)]
    base(cr, th)
    name = count.PLURAL[many].upper()
    if lay == "solve":
        for i, (l, d) in enumerate((("#FFF0B8", "#FFC233"), ("#C9F5FF", "#3DB8FF"), ("#FFD3E4", "#FF6FA5"))):
            panel(cr, 70 + i * 605, 300, 570, 560, l, d)

        def pics(c):
            for i in range(4):
                big(c, odd, 215 + 280 * (i % 2), 440 + 270 * (i // 2), 235, "color" if i == 3 else "base")
            for x, y in ((820, 430), (1100, 430), (960, 655)):
                big(c, many, x, y, 245)
        st(cr, pics, 10)
        LABELS.append((lambda c, x, y: R.text(c, "?", x, y, 470, WHITE, outline=NAVY, ow=46), 1565, 590, True))
        st(cr, lambda c: (peb(c, 660, 930, 1.35, "cheer", "up", (0, -0.4)), msto(c, 1290, 890, 0.50, "happy")))
        header(th, "CAN YOU SOLVE ", "%d?" % total)
    elif lay == "odd_row":
        st(cr, lambda c: [big(c, odd, 285 + 450 * i, 530, 425, "color" if i == at % 4 else "base") for i in range(4)], 15)
        st(cr, lambda c: peb(c, 960, 968, 1.95, "idle", "up", (0.35, -0.8), 1.0))
        header(th, "FIND THE ", "ODD ONE")
    elif lay == "odd_grid":
        st(cr, lambda c: [big(c, odd, 720 + 400 * (i % 3), 455 + 365 * (i // 3), 350, "color" if i == at % 6 else "base") for i in range(6)], 14)
        st(cr, lambda c: msto(c, 300, 770, 0.82, "surprise", True))
        header(th, "WHICH ONE IS ", "ODD?")
    else:
        left = lay == "count_the"          # the friend sits on the left or on the right
        dx = 640 if left else 0
        pts = [(250, 470), (610, 400), (980, 480), (430, 800), (800, 830), (1180, 800)][:k]
        rots = (-0.12, 0.08, -0.05, 0.1, -0.1, 0.06)
        st(cr, lambda c: [big(c, many, x + dx * 0.78, y, 330, "base", r) for (x, y), r in zip(pts, rots)], 15)
        if left:
            st(cr, lambda c: peb(c, 265, 790, 2.15, "think", "side", (0.7, -0.2)))
            header(th, "COUNT THE ", name + "!")
        else:
            st(cr, lambda c: msto(c, 1572, 745, 0.92, "think"))
            mark(1262, 560, "?", 82)
            header(th, "HOW MANY ", name + "?")


# ---------------------------------------------------------------- Pebble and Msto Playtime
GAMES = ["hide", "ball", "balloon", "cups", "tower"]


def playtime(cr, n):
    rng = random.Random(7919 * n)
    th, game, alt = (n + 3) % len(THEMES), GAMES[(n - 1) % len(GAMES)], (n - 1) // len(GAMES) % 2
    cols = P.COLORS[:]
    if n > len(GAMES):
        rng.shuffle(cols)
    base(cr, th)
    if game == "hide":
        places, hide = ["bush", "box", "tree"], ("bush", "box")[alt]
        if n > 1:
            rng.shuffle(places)
        for i, (l, d) in enumerate((("#E6FFD8", "#7BDC6A"), ("#FFF0B8", "#FFC233"), ("#D6EEFF", "#4CB6FF"))):
            panel(cr, 70 + i * 605, 300, 570, 600, l, d)

        def props(c):
            for i, p in enumerate(places):
                x = 355 + 605 * i
                if p == hide:
                    msto(c, x, 622 if p == "bush" else 648, 0.6, "smile")      # only the ears show
                {"bush": lambda: P.prop_bush(c, x, 845, 1.42), "box": lambda: P.prop_box(c, x, 845, 1.35),
                 "tree": lambda: P.prop_tree(c, x, 850, 1.02)}[p]()
        st(cr, props, 12)
        for x in (657, 1263):
            mark(x, 585, "?", 62)
        st(cr, lambda c: peb(c, 960, 985, 1.75, "idle", "side", (0.3, -0.5), 1.0))
        header(th, *(("WHERE IS ", "MSTO?"), ("CAN YOU FIND ", "MSTO?"))[alt])
    elif game == "ball":
        st(cr, lambda c: (peb(c, 400, 760, 2.5, ("cheer", "surprise")[alt], "up", (0.6, -0.4)),
                          msto(c, 1530, 745, 0.88, ("happy", "surprise")[alt]), P.ball(c, 960, 610, 190, 0.5 if n == 2 else rng.uniform(0, 2))))
        header(th, *(("COUNT THE ", "PASSES!"), ("HOW MANY ", "PASSES?"))[alt])
    elif game == "balloon":
        pts = [(560, 450), (760, 640), (960, 440), (1160, 640), (1360, 450)]
        pts = pts[alt:] if alt else pts
        st(cr, lambda c: [P.balloon(c, x, y, 148, col) for (x, y), col in zip(pts, cols)], 14)
        st(cr, lambda c: (peb(c, 285, 820, 2.0, ("surprise", "cheer")[alt], "up", (0.7, -0.5)), msto(c, 1625, 800, 0.72, ("surprise", "happy")[alt])))
        header(th, *(("HOW MANY ", "BALLOONS?"), ("COUNT THE ", "BALLOONS!"))[alt])
    elif game == "cups":
        cup = ["#FF4D5E", "#FFC233", "#3D9BFF"] if n <= len(GAMES) else cols
        st(cr, lambda c: [P.cup(c, x, 940, col, 360, 470) for x, col in zip((560, 960, 1360), cup)], 15)
        for x, t in ((560, "1"), (960, "2"), (1360, "3")):
            mark(x, 640, t, 70, "#FFFFFF", False)
        st(cr, lambda c: (peb(c, 218, 845, 1.7, ("think", "idle")[alt], "side", (0.8, -0.1), alt), msto(c, 1700, 800, 0.58, ("think", "surprise")[alt])))
        header(th, *(("WHERE IS THE ", "BALL?"), ("WHICH CUP HAS ", "IT?"))[alt])
    else:
        high = 6 - alt
        st(cr, lambda c: [P.block(c, 960 + (24 if i % 2 else -24), 985 - i * 124, 470, 120, cols[(i * 2 + i // 3) % 6]) for i in range(high)], 13)
        st(cr, lambda c: (peb(c, 400, 790, 2.35, ("idle", "surprise")[alt], "up", (0.7, -0.4)), msto(c, 1530, 745, 0.86, ("happy", "surprise")[alt])))
        header(th, *(("COUNT THE ", "BLOCKS!"), ("HOW MANY ", "BLOCKS?"))[alt])


# ---------------------------------------------------------------- Kids IQ Quiz
IQ_LAYOUTS = ["odd", "shadow", "next", "zoom", "count"]


def iq_quiz(cr, n):
    """One big question from this kind of quiz; the pictures come from a different topic every week."""
    th, lay = (n - 1) % len(THEMES), IQ_LAYOUTS[(n - 1) % 5]
    topics = list(pics.ITEMS)
    t = topics[(n * 7 - 7) % len(topics)]
    rng = random.Random(613 * n)
    pool = [k for k in pics.ITEMS[t] if lay not in ("shadow",) or pics.NAME[k] not in pics.ROUND]
    rng.shuffle(pool)
    base(cr, th)
    cols = (("#FFF0B8", "#FFC233"), ("#C9F5FF", "#3DB8FF"), ("#FFD3E4", "#FF6FA5"), ("#E6FFD8", "#7BDC6A"))
    if lay == "odd":
        import iq
        other = rng.choice(sorted(x for x in topics if iq.GROUP[x] != iq.GROUP[t]))
        four = pool[:3] + [rng.choice(list(pics.ITEMS[other]))]
        rng.shuffle(four)
        for i, k in enumerate(four):
            panel(cr, 60 + i * 457, 330, 425, 470, *cols[i])
        st(cr, lambda c: [pics.draw(c, k, 345, 272 + i * 457, 565) for i, k in enumerate(four)], 9)
        for i in range(4):
            mark(60 + i * 457 + 40, 345, "ABCD"[i], 50, flip=False)
        st(cr, lambda c: (peb(c, 760, 955, 1.55, "think", "side", (0.2, -0.8), 1.0), msto(c, 1230, 955, 0.45, "think")))
        header(th, "KIDS IQ ", "QUIZ!")
    elif lay == "shadow":
        panel(cr, 90, 300, 700, 700, "#FFFFFF", "#DCEBFA")
        pics.shadow(cr, pool[0], 560, 440, 650)
        three = pool[:3]; rng.shuffle(three)
        st(cr, lambda c: [pics.draw(c, k, 300, 1010 + i * 330, 480) for i, k in enumerate(three)], 14)
        st(cr, lambda c: (peb(c, 1070, 880, 1.8, "surprise", "up", (-0.6, -0.3)), msto(c, 1590, 905, 0.52, "surprise")))
        header(th, "WHOSE ", "SHADOW?")
    elif lay == "next":
        a, b = pool[:2]
        st(cr, lambda c: [pics.draw(c, k, 330, 235 + i * 362, 490) for i, k in enumerate((a, b, a, b))], 14)
        LABELS.append((lambda c, x, y: R.text(c, "?", x, y, 400, WHITE, outline=NAVY, ow=46), 1690, 490, True))
        st(cr, lambda c: (peb(c, 640, 890, 1.9, "think", "side", (0.7, -0.4), 1.0), msto(c, 1290, 915, 0.5, "happy")))
        header(th, "WHAT COMES ", "NEXT?")
    elif lay == "zoom":
        cr.save(); cr.new_path(); cr.arc(960, 640, 372, 0, 7); cr.set_source_rgb(*WHITE); cr.fill()
        cr.arc(960, 640, 340, 0, 7); cr.clip(); cr.set_source_rgb(*hexc("#EAF4FF")); cr.paint(); dx, dy = pics.detail(pool[0], .46); pics.draw(cr, pool[0], 1500, 960 - dx * 1500, 640 - dy * 1500); cr.restore()
        mark(1290, 380, "?", 92)
        st(cr, lambda c: (peb(c, 300, 800, 2.2, "search", "side", (0.8, -0.2), 1.0), msto(c, 1600, 770, 0.85, "think")))
        header(th, "WHAT ", "IS IT?")
    else:
        import iq
        k, c_ = pool[0], 5 + n % 3
        pts = [(250, 470), (610, 400), (980, 480), (430, 800), (800, 830), (1180, 800), (1290, 430)][:c_]
        st(cr, lambda c: [pics.draw(c, k, 310, x, y, r) for (x, y), r in zip(pts, (-.12, .08, -.05, .1, -.1, .06, .1))], 14)
        st(cr, lambda c: msto(c, 1610, 760, 0.88, "think"))
        header(th, "HOW MANY ", iq.many(k).upper() + "?")


def choices(cr, n):
    """One moment, two answers: share the cookies or eat them all?"""
    th = (n + 2) % len(THEMES)
    base(cr, th)
    for x, col, k in ((60, ("#D9FBE3", "#7BDC6A"), 1), (980, ("#FFD9DF", "#FF7A8F"), 0)):
        panel(cr, x, 290, 880, 700, *col)
        st(cr, lambda c: (peb(c, x + 250, 730, 1.95, "cheer", "side", (.4, 0)), msto(c, x + 655, 640, .56, "happy" if k else "sad")))
        st(cr, lambda c: [pics.draw(c, "cookie", 190, px, 885) for px in ((x + 250, x + 610) if k else (x + 160, x + 345))], 12)
    header(th, "GOOD ", "CHOICE?")
    mark(960, 620, "?", 105)


# ---------------------------------------------------------------- output
def draw(sid, n):
    """Colors and layouts come back together after 30 weeks; then the picture is mirrored, so 60 weeks all differ."""
    mirror = (n - 1) // 30 % 2 == 1
    s, cr = surf(W, H)
    LABELS.clear()
    {"marathon": marathon, "playtime": playtime, "iq-quiz": iq_quiz, "choice-long": choices}[sid](cr, n)
    if mirror:
        flat = np.ascontiguousarray(arr(s)[:, ::-1])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H, bytearray(flat.tobytes()), W * 4)
        cr = cairo.Context(s)
    for fn, x, y, flip in LABELS:
        cr.new_path(); fn(cr, W - x if mirror and flip else x, y)
    return cv2.resize(arr(s)[:, :, :3], (1280, 720), interpolation=cv2.INTER_AREA)


def build(sid, n, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if not cv2.imwrite(path, draw(sid, n), [cv2.IMWRITE_JPEG_QUALITY, 93]):
        raise RuntimeError("could not write " + path)
    return path


def check(weeks):
    """Smallest difference between any two thumbnails of a series, and between neighbours (0 = the same picture)."""
    for sid in SERIES:
        small = [cv2.resize(draw(sid, n), (160, 90), interpolation=cv2.INTER_AREA).astype(np.int16) for n in range(1, weeks + 1)]
        d = [(float(np.abs(small[a] - small[b]).mean()), a + 1, b + 1) for a in range(weeks) for b in range(a)]
        print(sid, "closest pair", min(d), "closest neighbours", min(x for x in d if x[1] - x[2] == 1))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check(int(sys.argv[2]))
    else:
        print(build(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
