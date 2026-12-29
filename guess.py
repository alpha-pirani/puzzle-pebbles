"""Guess the ...! Shorts: a dark shadow, three seconds to think, then the picture and its name.
Five rounds, about 28 seconds, and the first shadow is on screen from the very first frame (no intro)."""
import math
import random

import cairocffi as cairo

import pics
import render as R

hexc = R.hexc
CARD = (110, 520, 860, 860)
THINK, SHOW = 3.0, 1.9
ROUND = 0.35 + THINK + SHOW


EP = dict(topic="fruit", mode="shadow", items=[])
MODES = ["shadow", "zoom", "tiles"]


def plan(n):
    """Topic, way of hiding and five pictures of episode n. Fifteen topics take turns, and each time a topic comes
    back it hides its pictures in another way."""
    topics = list(pics.TOPICS)
    r, i = divmod(n - 1, len(topics))
    topic, mode = topics[i], MODES[(i + r) % 3]
    pool = [k for k in pics.ITEMS[topic] if mode != "shadow" or pics.NAME[k] not in pics.ROUND]
    rng = random.Random(9176 * n + 5)
    rng.shuffle(pool)
    return topic, mode, pool[:5]


def setup(n):
    EP["topic"], EP["mode"], EP["items"] = plan(n)
    EP["n"] = n


BGS = [("#7ED0FF", "#2F9BF0"), ("#FFA9C6", "#F0588F"), ("#9BE89A", "#35B45E"), ("#FFDA6B", "#FFA51F"), ("#C3A6FF", "#7E57EA")]


def hidden(cr, k, i, p, t):
    """The picture before the answer. p goes from 0 to 1 while the time runs."""
    if EP["mode"] == "shadow":
        cr.rotate(.05 * math.sin(t * 2.2)); pics.shadow(cr, k, 640)
    elif EP["mode"] == "zoom":          # starts very close and slowly moves back
        z = 3.4 - 1.4 * p
        dx, dy = pics.detail(k, .38); ox, oy = -dx * 560, -dy * 560
        cr.save(); cr.arc(0, 0, 330, 0, 7); cr.clip(); cr.set_source_rgb(*hexc("#EAF4FF")); cr.paint()
        cr.scale(z, z); pics.draw(cr, k, 560, ox, oy); cr.restore()
        cr.new_path(); cr.arc(0, 0, 330, 0, 7); cr.set_source_rgb(*R.NAVY); cr.set_line_width(22); cr.stroke()
    else:                               # nine puzzle tiles that go away one by one
        pics.draw(cr, k, 640)
        order = list(range(9)); random.Random(i * 17 + EP["n"]).shuffle(order)
        gone = 1 + p * 4.2
        for j, c in enumerate(order):
            q = 1 - R.clamp((gone - j) * 3) if j < 5 else 1
            if q > 0:
                x, y = (c % 3 - 1) * 224, (c // 3 - 1) * 224
                cr.save(); cr.translate(x, y); cr.scale(q, q); R.rrect(cr, -109, -109, 218, 218, 34)
                cr.set_source_rgb(*hexc(("#3D9BFF", "#FF7AA8", "#FFB020")[(c % 3 + c // 3) % 3])); cr.fill()
                R.text(cr, "?", 0, 0, 120, R.WHITE); cr.restore()


def fit(cr, s, size, maxw):
    cr.select_font_face(R.FONT, 0, 1); cr.set_font_size(size)
    return min(size, size * maxw / cr.text_extents(s)[2])


# ---------------------------------------------------------------- one round
def draw_round(cr, i, t, start, register):
    k_ = EP["items"][i]; name = pics.NAME[k_]; word = pics.TOPICS[EP["topic"]][0] + "!"
    a, b = BGS[(i + EP["n"] - 1) % 5]; t0 = .35; tr = t0 + THINK; cx, cy = 540, CARD[1] + CARD[3] / 2
    if register:
        if i:
            R.sfx(start, "whoosh", .55, .3)
        R.sfx(start + .1, "pop_big", .5)
        R.sfx(start + .55, "pebble_hmm", .75, .3)
        for k in range(3):
            R.sfx(start + t0 + k, "tick_hi" if k == 2 else "tick", .5)
        R.sfx(start + tr, "ding", .8); R.sfx(start + tr + .03, "sparkle", .55); R.sfx(start + tr + .25, "pebble_yay", .85, .3)
        return
    g = cairo.RadialGradient(cx, cy, 80, cx, cy, 1250); g.add_color_stop_rgb(0, *hexc(a)); g.add_color_stop_rgb(1, *hexc(b)); cr.set_source(g); cr.paint()
    cr.save(); cr.translate(cx, cy); cr.rotate((start + t) * .06); cr.set_source_rgba(1, 1, 1, .10)
    for k in range(12):
        cr.move_to(0, 0); cr.arc(0, 0, 1700, k * math.pi / 6, k * math.pi / 6 + math.pi / 12); cr.close_path(); cr.fill()
    cr.restore()
    R.text(cr, "GUESS THE", 540, 300, 120, R.WHITE, outline=R.NAVY, ow=26)
    R.text(cr, word, 540, 432, fit(cr, word, 165, 930), hexc("#FFE14D"), outline=R.NAVY, ow=32)
    # card; on round 1 it is already there in the first frame
    k = 1 if i == 0 else R.out_cubic(t / .3)
    x, y, w, h = CARD; dx = (1 - k) * 1100
    cr.save(); cr.translate(dx, 0)
    cr.set_source_rgba(.05, .1, .25, .22); R.rrect(cr, x, y + 18, w, h, 90); cr.fill()
    cr.set_source_rgb(1, 1, 1); R.rrect(cr, x, y, w, h, 90); cr.fill()
    found = t >= tr
    cr.save(); cr.translate(cx, cy)
    if not found:
        p = 1 + .025 * math.sin((start + t) * 4); cr.scale(p, p)
        hidden(cr, k_, i, R.clamp((t - t0) / THINK), start + t)
        cr.restore(); cr.save(); cr.translate(cx, cy)
        R.text(cr, "?", 352, -345, 130, hexc("#FF4D6D"), rot=.15 * math.sin((start + t) * 3))
    else:
        u = R.popk(t, tr, .4); cr.scale(.75 + .25 * u, .75 + .25 * u); cr.rotate(.05 * math.sin((t - tr) * 6)); pics.draw(cr, k_, 660)
    cr.restore()
    for j in range(5):        # progress dots
        cr.new_path(); cr.arc(cx + (j - 2) * 56, y + h - 48, 15, 0, 7); cr.set_source_rgb(*hexc("#22C55E" if j < i or (j == i and found) else "#DCE5EF")); cr.fill()
    cr.restore()
    # timer bar, then the name in the same place
    by = 1470
    if not found:
        p = R.clamp(1 - (t - t0) / THINK)
        cr.set_source_rgba(1, 1, 1, .5); R.rrect(cr, 330, by - 32, 620, 64, 32); cr.fill()
        if p > .03:
            cr.set_source_rgb(*hexc("#22C55E" if p > .66 else "#FFC233" if p > .33 else "#FF4D6D")); R.rrect(cr, 330, by - 32, max(64, 620 * p), 64, 32); cr.fill()
        n = max(1, min(3, math.ceil(p * 3)))
        cr.new_path(); cr.set_source_rgb(*R.NAVY); cr.arc(300, by, 78, 0, 7); cr.fill(); R.text(cr, str(n), 300, by, 100, R.WHITE)
    else:
        size = fit(cr, name.upper() + "!", 165, 880)
        R.text(cr, name.upper() + "!", 540, by, size, R.WHITE, outline=R.NAVY, ow=34, scale=R.popk(t, tr + .08, .35))
    # Pebble looks up at the card
    j = 60 * abs(math.sin((t - tr) * 5.2)) if found and t - tr < 1.2 else 0
    R.pebble2(cr, 215, 1735 - j, 1.35, start + t + 1.0, "cheer" if found else "think", (.4, -.8), "up" if found else "side", 0.0)
    if found:
        R.confetti(cr, t, tr, cx, cy, n=60, seed=i + 5, spread=900)


def draw_end(cr, t, start, register):
    if register:
        R.sfx(start, "whoosh", .5); R.sfx(start + .3, "pebble_giggle", .85); R.sfx(start + .1, "pop_big", .5)
        return
    R.background(cr, start + t)
    R.text(cr, "How many did", 540, 420, 118, R.NAVY, scale=R.popk(t, .05)); R.text(cr, "you guess?", 540, 560, 150, hexc("#FF4D6D"), outline=R.WHITE, ow=24, scale=R.popk(t, .15))
    for i, n in enumerate(EP["items"]):
        k = R.popk(t, .25 + i * .12)
        if k > 0:
            cr.save(); cr.translate((250, 540, 830, 390, 690)[i], 830 if i < 3 else 1120); cr.scale(k, k); pics.draw(cr, n, 240); cr.restore()
    R.pebble2(cr, 540, 1500 - 40 * abs(math.sin(t * 5)) * (t < 1.3), 2.0, start + t, "cheer", (0, -.3), "up", 0.0)


def build_scenes():
    sc = [("round%d" % i, ROUND, (lambda i: lambda cr, t, s, reg: draw_round(cr, i, t, s, reg))(i)) for i in range(5)]
    return sc + [("end", 2.6, draw_end)]


register_all, render_scene = R.register_all, R.render_scene


# ---------------------------------------------------------------- YouTube text
HOW = dict(shadow="Look at the shadow", zoom="Look at the close-up", tiles="Watch the tiles disappear")
TITLES = dict(shadow=["Guess the {T} by Its Shadow! {e} Quiz for Kids | Puzzle Pebbles", "Whose Shadow Is It? {e} Guess the {T} | Kids Quiz"],
              zoom=["Guess the {T} Up Close! {e} Zoom Quiz for Kids | Puzzle Pebbles", "What Is It? {e} Zoomed-In {T} Quiz for Kids"],
              tiles=["Guess the Hidden {T}! {e} Quiz for Kids | Puzzle Pebbles", "Can You Guess the {T}? {e} Hidden Picture Quiz for Kids"])


def metadata(n):
    topic, mode, its = plan(n)
    word, emo, _ = pics.TOPICS[topic]
    T, low = word.title(), word.lower()
    title = TITLES[mode][(n - 1) // 15 % 2].format(T=T, e=emo)
    if n > 30:
        title = title.replace(" | ", " #%d | " % n) if " | " in title else title + " #%d" % n
    names = [pics.NAME[k] for k in its]
    desc = [f"Guess the {low}! {HOW[mode]}, think for 3 seconds, and say the name out loud with Pebble.", "",
            "Five quick rounds that help kids look closely, think and learn English words.",
            "No talking and no music, just playful sounds. Made for kids ages 3 to 8.", "",
            "Answers for grown-ups: " + ", ".join(names), "", "New guessing games every week on Puzzle Pebbles.", "",
            "#shorts #guessthe%s #quizforkids #kidslearning #puzzlesforkids" % low.replace(" ", "")]
    tags = [f"guess the {low}", f"guess the {low} quiz", f"{low} quiz for kids", f"{low} names for kids", "quiz for kids", "guessing game for kids",
            "guess the picture", "kids learning videos", "preschool learning", "kindergarten learning", "english vocabulary for kids",
            "puzzle pebbles"] + [w for w in names]
    return dict(series="guess", episode=n, title=title[:100], description="\n".join(desc), tags=tags, levels=names)


def still(time_abs, path):
    start = 0.0
    for _, dur, fn in build_scenes():
        if time_abs < start + dur:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, R.W, R.H); cr = cairo.Context(s)
            fn(cr, time_abs - start, start, False); R.watermark(cr, R.W, R.H); s.write_to_png(path); return
        start += dur
