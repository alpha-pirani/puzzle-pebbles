"""Custom thumbnails (1280x720 JPEG) for the long videos: Puzzle Marathon and Pebble and Msto Playtime.

  python3 thumbnail.py marathon 1 out/marathon-001.jpg     one thumbnail
  python3 thumbnail.py check 60                            test that 60 weeks in a row all look different

Every week looks different. The marathon shows a real puzzle from that episode and rotates its background color,
headline and expressions; the playtime rotates its six games, sky color and headline.
"""
import math
import os
import random
import sys

import cairocffi as cairo
import cv2
import numpy as np

import items
import render as R

W, H = 1920, 1080
hexc, NAVY, WHITE = R.hexc, R.NAVY, R.WHITE
SERIES = ("marathon", "playtime")


def words(cr, s, x, y, size, fill, rot=0.0):
    """Headline with a thick dark outline, so it reads at phone size on any background."""
    R.text(cr, s, x, y + size * 0.05, size, NAVY, outline=NAVY, ow=size * 0.25, rot=rot)
    R.text(cr, s, x, y, size, fill, outline=NAVY, ow=size * 0.2, rot=rot)


# ---------------------------------------------------------------- Puzzle Marathon
# background light, background dark, color of the first headline line
THEMES = [("#4CC3FF", "#1E8FE6", "#FFD93B"), ("#FFC940", "#FF9A1F", "#FFFFFF"), ("#7BDC6A", "#2FAE57", "#FFE24A"),
          ("#FF8FB8", "#F0518B", "#FFE24A"), ("#A98BFF", "#7450E8", "#FFE24A"), ("#FF8A73", "#E8452F", "#FFE24A"),
          ("#6E8CFF", "#3A4FDB", "#FFD93B")]
# card, (line, size, y) twice. {c} is the number of puzzles in the video
HEADS = [("odd", ("{c}", 330, 215), ("PUZZLES!", 190, 455)), ("count", ("HOW", 250, 190), ("MANY?", 240, 440)),
         ("odd", ("FIND", 270, 200), ("IT!", 290, 450)), ("count", ("COUNT", 230, 195), ("IT!", 290, 450))]
# Pebble's mood, arms and magnifier, Msto's mood
FACES = [("surprise", "up", 0.0, "happy"), ("search", "side", 1.0, "surprise"), ("cheer", "up", 0.0, "happy"),
         ("think", "side", 0.0, "think"), ("cheer", "wave", 0.0, "surprise")]


def rays(cr, cx, cy, light, dark, n=18):
    cr.set_source_rgb(*hexc(dark)); cr.paint()
    cr.set_source_rgb(*hexc(light))
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        cr.move_to(cx, cy); cr.line_to(cx + 2600 * math.cos(a), cy + 2600 * math.sin(a))
        cr.line_to(cx + 2600 * math.cos(b), cy + 2600 * math.sin(b)); cr.close_path(); cr.fill()
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, 900)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(g); cr.paint()


def pick_level(n):
    """A puzzle from episode n for the card. Its picture is not one the last four thumbnails used, nor the one from
    the last time this color and headline came together."""
    cycle = math.lcm(len(THEMES), len(HEADS))
    import marathon as M
    used, L = [], None
    for e in range(1, n + 1):
        card = HEADS[(e - 1) % len(HEADS)][0]
        levels = M.plan(e)
        if card == "odd":
            opts = [l for l in levels if l.get("odd_type") == "color"]
        else:
            opts = [l for l in levels if l.get("objs") and l["diff"] != "HARD"]
        avoid = used[-4:] + used[-cycle:][:1] * (e > cycle)
        L = next((l for l in opts if l["kind"] not in avoid), opts[0])
        used.append(L["kind"])
    return L, len(levels)


def marathon(cr, n):
    import playtime as P
    L, total = pick_level(n)
    light, dark, col = THEMES[(n - 1) % len(THEMES)]
    card, *lines = HEADS[(n - 1) % len(HEADS)]
    rays(cr, 560, 560, light, dark)
    cr.save(); cr.translate(535, 555); cr.rotate(-0.045)
    R.rrect(cr, -450, -430, 900, 900, 70); cr.set_source_rgba(0.05, 0.12, 0.25, 0.28); cr.fill()
    R.rrect(cr, -450, -455, 900, 900, 70); cr.set_source_rgb(*WHITE); cr.fill()
    if card == "odd":
        for i in range(9):
            cr.save(); cr.translate(-275 + 275 * (i % 3), -280 + 275 * (i // 3))
            items.draw(L["kind"], cr, 245, L["odd_type"] if i == L["odd"] else "base")
            cr.restore()
    else:
        x, y, w, h = R.CARD
        cr.save(); cr.translate(0, -5); cr.scale(890 / w, 890 / h); cr.translate(-x - w / 2, -y - h / 2)
        for o in L["objs"]:
            cr.save(); cr.translate(o["x"], o["y"]); cr.rotate(o["rot"]); items.draw(o["kind"], cr, L["size"]); cr.restore()
        cr.restore()
    cr.restore()
    for (s, size, y), fill, rot in zip(lines, (hexc(col), WHITE), (-0.04, 0.02)):
        words(cr, s.format(c=total), 1440, y, size, fill, rot)
    mood, arms, lens, fox = FACES[(n - 1) % len(FACES)]
    pebble(cr, 1230, 1010, 1.62, mood, arms, (-0.75, -0.05), lens)
    P.msto(cr, 1650, 1015, 0.46, 0.6, fox)


# ---------------------------------------------------------------- Pebble and Msto Playtime
SKIES = ["#2FA4F5", "#FF7EB0", "#8E6BF0", "#FF9A3D", "#14B8B0"]
GAMES = ["hide", "ball", "balloon", "cups", "dance", "tower"]
LINES = dict(hide=[("HIDE & SEEK!", 250), ("FIND MSTO!", 280)], ball=[("LET'S PLAY!", 270), ("CATCH!", 310)],
             balloon=[("POP! POP!", 280), ("BALLOONS!", 280)], cups=[("WHERE IS IT?", 250), ("WHICH CUP?", 260)],
             dance=[("LET'S DANCE!", 250), ("COPY ME!", 300)], tower=[("BUILD IT!", 290), ("SO TALL!", 300)])


def pebble(cr, x, gy, s, mood, arms, look, lens=0.0, jump=0.0):
    import playtime as P
    s *= P.PEB_K
    P.shadow(cr, x, gy, 100 * s, 1 - jump / 600)
    cr.save(); cr.translate(x, gy - jump - 82 * s)
    R.pebble2(cr, 0, 0, s, 0.6, mood, look, arms, lens, wave=1.2, shadow=False)
    cr.restore()


def playtime(cr, n):
    import playtime as P
    rng = random.Random(7919 * n)
    game, alt = GAMES[(n - 1) % len(GAMES)], (n - 1) // len(GAMES) % 2
    sky = hexc(SKIES[(n - 1) % len(SKIES)])
    gy = 1000
    cr.set_source_rgb(*hexc("#9ED8FF")); cr.paint()
    cr.save(); cr.translate(0, 90); P.background(cr, 0.0); cr.restore()
    g = cairo.LinearGradient(0, 0, 0, 620)
    g.add_color_stop_rgba(0, *sky, 1); g.add_color_stop_rgba(0.45, *sky, 0.75); g.add_color_stop_rgba(1, *sky, 0)
    cr.set_source(g); cr.rectangle(0, 0, W, 620); cr.fill()
    line, size = LINES[game][alt]
    words(cr, line, 960, 190, size, hexc("#FFE24A") if n % 2 else WHITE, -0.02 if n % 2 else 0.02)
    cols = P.COLORS[:]
    if n > 1:
        rng.shuffle(cols)
    if game == "hide":
        if alt:
            P.prop_bush(cr, 170, gy - 60, 1.15)
            P.msto(cr, 1410, gy - 130, 0.56, 0.6, "surprise")
            P.prop_box(cr, 1410, gy + 40, 1.45); P.prop_box(cr, 1755, gy + 10, 0.95)
        else:
            P.prop_tree(cr, 190, gy - 70, 1.25)
            P.msto(cr, 1400, gy - 95, 0.56, 0.6, "happy")
            for x, dy, k in ((1260, 40, 1.2), (1640, 40, 1.2), (1450, 60, 1.25)):
                P.prop_bush(cr, x, gy + dy, k)
        pebble(cr, 650, gy, 2.5 / P.PEB_K, "search", "side", (0.7, -0.1), 1.0)
    elif game == "ball":
        pebble(cr, 480, gy, 1.95, ("cheer", "surprise")[alt], "up", (0.6, -0.4), jump=60 * alt)
        P.msto(cr, 1440, gy, 0.6, 0.6, ("happy", "surprise")[alt])
        P.ball(cr, 975, 560, 135, rng.uniform(0, 1))
    elif game == "balloon":
        for (x, y, r), col in zip(((770, 560, 105), (960, 470, 120), (1150, 580, 100), (960, 780, 95)), cols):
            P.balloon(cr, x, y, r, col)
        pebble(cr, 400, gy, 1.9, ("surprise", "cheer")[alt], "up", (0.7, -0.4))
        P.msto(cr, 1530, gy, 0.6, 0.6, ("surprise", "happy")[alt])
    elif game == "cups":
        for i, x in enumerate((720, 960, 1200)):
            P.shadow(cr, x, gy, 120)
            up = 150 if alt and i == n % 3 else 0
            if up:
                P.ball(cr, x, gy - 55, 55, 0.4)
            P.cup(cr, x, gy - up, cols[i], 225, 290)
        pebble(cr, 360, gy, 1.75, ("think", "surprise")[alt], ("side", "up")[alt], (0.7, -0.2))
        P.msto(cr, 1580, gy, 0.56, 0.6, ("think", "happy")[alt])
    elif game == "dance":
        for x, y, k, a in ((820, 470, 190, -0.2), (1100, 520, 150, 0.25), (960, 740, 120, 0.0)):
            cr.save(); cr.translate(x, y); cr.rotate(a); items.draw("star", cr, k); cr.restore()
        pebble(cr, 480, gy, 1.9, "cheer", ("up", "wave")[alt], (0.5, -0.3), jump=90)
        P.msto(cr, 1440, gy, 0.58, 0.6, "happy", jump=70, rot=0.12)
    else:
        for i in range(5 + alt):
            P.block(cr, 960 + (14 if i % 2 else -14), gy - 55 - i * 104, 300, 100, cols[i % len(cols)])
        pebble(cr, 440, gy, 1.9, ("cheer", "surprise")[alt], "up", (0.7, -0.4))
        P.msto(cr, 1490, gy, 0.58, 0.6, ("happy", "surprise")[alt])


# ---------------------------------------------------------------- output
def draw(sid, n):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    {"marathon": marathon, "playtime": playtime}[sid](cairo.Context(s), n)
    s.flush()
    im = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(H, W, 4)[:, :, :3]
    return cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)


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
