"""What Comes Next? Shorts: a pattern of pictures with a "?" at the end. Three levels, easy to hard.
Uses the scenes and helpers in render.py (same intro, Pebble, timer and outro as the other Shorts)."""
import math
import random

import items
import render as R

INTRO = [("WHAT", 130), ("COMES", 176), ("NEXT?", 232)]
OUTRO = ["What came", "next?"]
STYLE = [
    dict(T=6, label="LEVEL 1", diff="EASY", col="#22C55E", slots=6, cols=3, units=["AB"]),
    dict(T=7, label="LEVEL 2", diff="MEDIUM", col="#FF9F1C", slots=8, cols=4, units=["AAB", "ABB", "ABC"]),
    dict(T=9, label="LEVEL 3", diff="HARD", col="#FF4D6D", slots=10, cols=5, units=["ABC", "AABB", "ABAC", "AABC"]),
]
KINDS = ["balloon", "fish", "star", "apple", "car", "ladybug", "flower", "cupcake", "sun", "mushroom",
         "icecream", "chick", "umbrella", "heart"]
PLURAL = dict(balloon="balloons", fish="fish", star="stars", apple="apples", car="cars", ladybug="ladybugs",
              flower="flowers", cupcake="cupcakes", sun="suns", mushroom="mushrooms", icecream="ice creams",
              chick="chicks", umbrella="umbrellas", heart="hearts")


# ---------------------------------------------------------------- plan
def _choices(n):
    out, prev = [], set()
    for e in range(1, n + 1):
        rng = random.Random(7919 * e + 17)
        used, levels = set(), []
        for st in STYLE:
            unit = rng.choice(st["units"])
            letters = sorted(set(unit))
            opts = [k for k in KINDS if k not in used and k not in prev]
            if len(opts) < len(letters):
                opts = [k for k in KINDS if k not in used]
            picks = rng.sample(sorted(opts), len(letters))
            used.update(picks)
            kinds = dict(zip(letters, picks))
            seq = [kinds[unit[i % len(unit)]] for i in range(st["slots"])]
            levels.append(dict(unit=unit, seq=seq, seed=rng.randrange(1 << 30)))
        prev = {k for lv in levels for k in lv["seq"]}
        out.append(levels)
    return out


def plan(n):
    levels = []
    for st, lv in zip(STYLE, _choices(n)[n - 1]):
        L = {k: st[k] for k in ("T", "label", "diff", "col")}
        L.update(kind=lv["seq"][-1], seq=lv["seq"], unit=lv["unit"], cols=st["cols"], seed=lv["seed"],
                 n=3, fn=(draw_level, level_len))
        levels.append(L)
    return levels


def level_len(L):
    return 1.2 + L["T"] + 2.5 + 0.45


# ---------------------------------------------------------------- layout
def slot_pos(L, i):
    """Centre of slot i. The pictures run along a snake: top row left to right, bottom row right to left."""
    x, y, w, h = R.CARD
    cols = L["cols"]
    pad = 70
    cell = (w - 2 * pad) / cols
    r, c = divmod(i, cols)
    if r % 2:
        c = cols - 1 - c
    return x + pad + cell * (c + 0.5), y + h * (0.30 if r == 0 else 0.70), cell


def _track(cr, L):
    n = len(L["seq"]); cols = L["cols"]
    x0, y0, cell = slot_pos(L, 0)
    xe, ye, _ = slot_pos(L, cols - 1)
    xs, ys, _ = slot_pos(L, cols)
    xl, yl, _ = slot_pos(L, n - 1)
    bulge = min(120.0, R.CARD[0] + R.CARD[2] - 36 - xe)
    cr.save()
    cr.set_line_width(34); cr.set_line_cap(1); cr.set_line_join(1)
    cr.set_source_rgb(*R.hexc("#E3EDF8"))
    cr.new_path(); cr.move_to(x0, y0); cr.line_to(xe, ye)
    cr.curve_to(xe + bulge * 1.35, ye, xs + bulge * 1.35, ys, xs, ys)
    cr.line_to(xl, yl); cr.stroke()
    cr.restore()
    # small arrows pointing along the track
    cr.set_source_rgb(*R.hexc("#B9CCE2"))
    for i in range(n - 1):
        ax, ay, _ = slot_pos(L, i); bx, by, _ = slot_pos(L, i + 1)
        if abs(ay - by) > 5:      # the turn at the end of a row
            continue
        mx, my = (ax + bx) / 2, ay
        d = 1 if bx > ax else -1
        cr.new_path(); cr.move_to(mx - 11 * d, my - 15); cr.line_to(mx + 13 * d, my); cr.line_to(mx - 11 * d, my + 15)
        cr.close_path(); cr.fill()


# ---------------------------------------------------------------- drawing
def draw_level(cr, L, t, start, register):
    T = L["T"]; dur = level_len(L); seq = L["seq"]; n = len(seq)
    t_reveal = 1.2 + T; t_out = dur - 0.45
    off = R.card_offset(t, t_out)
    if register:
        R.sfx(start, "whoosh", 0.7, 0.4)
        R.sfx(start + t_out, "whoosh_out", 0.6, -0.4)
    if R.DRAW_BG:
        R.background(cr, start + t)
    R.draw_header(cr, L, t, t_out, start, register)
    found = t >= t_reveal
    if not found:
        R.text(cr, "What comes next?", 470, 340, 76, R.NAVY, scale=R.popk(t, 0.3))
    else:
        k = R.popk(t, t_reveal + 0.3) * (1 - R.in_back((t - t_out) / 0.45) if t > t_out else 1)
        name = items.NAMES[L["kind"]][0].upper()
        R.text(cr, "IT'S A %s!" % name if name[0] not in "AEIOU" else "IT'S AN %s!" % name, 495, 340,
               92 if len(name) < 8 else 76, R.GREEN, outline=R.WHITE, ow=16, scale=k)
    cr.save(); cr.translate(off, 0)
    qx, qy, cell = slot_pos(L, n - 1)
    peek, cheering, PX, PS = R.draw_peek(cr, t, start, t_reveal, (qx, qy), register)
    R.draw_card(cr)
    size = cell * {3: 0.9, 4: 0.95, 5: 1.12}[L["cols"]]
    kt = R.popk(t, 0.45, 0.35)
    if kt > 0:
        cr.save(); cr.translate(540, 0); cr.scale(1, 1); cr.translate(-540, 0)
        _track(cr, L)
        cr.restore()
    for i, kind in enumerate(seq):
        cx, cy, _ = slot_pos(L, i)
        last = (i == n - 1)
        t_in = 0.55 + 0.6 * i / n
        if register:
            R.sfx(start + t_in, "pop%d" % (i % 6), 0.35, (cx - 540) / 700)
        k = R.popk(t, t_in, 0.3)
        if k <= 0:
            continue
        bob = 5 * math.sin((start + t) * 2.6 + i * 0.9)
        if not last:
            # a gentle wave runs along the pattern so children can read it in order
            wave = 0.0
            if not found and t > 1.9:
                ph = ((t - 1.9) % (n * 0.34 + 1.2)) / 0.34 - i
                wave = math.sin(min(1.0, max(0.0, ph)) * math.pi) if 0 < ph < 1 else 0.0
            sc = k * (1 + 0.14 * wave)
            alpha = 1.0
            if found:
                alpha = 1 - 0.55 * R.out_cubic((t - t_reveal) / 0.35)
            cr.save(); cr.translate(cx, cy + bob - 12 * wave); cr.scale(sc, sc)
            if alpha < 1:
                cr.push_group(); items.draw(kind, cr, size); cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
            else:
                items.draw(kind, cr, size)
            cr.restore()
        else:
            # the empty slot with the question mark
            cr.save(); cr.translate(cx, cy); cr.scale(k, k)
            if not found:
                pulse = 1 + 0.05 * math.sin((start + t) * 5)
                cr.scale(pulse, pulse)
                cr.set_source_rgb(*R.hexc(L["col"])); cr.set_line_width(9); cr.set_dash([22, 16], (start + t) * 40)
                cr.arc(0, 0, size * 0.52, 0, 2 * math.pi); cr.stroke(); cr.set_dash([])
                cr.set_source_rgba(*R.hexc(L["col"]), 0.12); cr.arc(0, 0, size * 0.52, 0, 2 * math.pi); cr.fill()
                R.text(cr, "?", 0, 6 + 5 * math.sin((start + t) * 4), size * 0.8, R.hexc(L["col"]))
            else:
                a = R.popk(t, t_reveal + 0.05, 0.45)
                cr.set_source_rgba(*R.hexc("#22C55E"), 0.18 * min(1, a)); cr.arc(0, 0, size * 0.56, 0, 2 * math.pi); cr.fill()
                if a > 0:
                    cr.save(); cr.scale(a * 1.08, a * 1.08); items.draw(kind, cr, size * 1.04); cr.restore()
                rp = R.out_cubic((t - t_reveal - 0.1) / 0.45)
                if rp > 0:
                    cr.set_source_rgb(*R.GREEN); cr.set_line_width(12); cr.set_line_cap(1)
                    cr.arc(0, 0, size * 0.62, -math.pi / 2, -math.pi / 2 + 2 * math.pi * rp); cr.stroke()
            cr.restore()
    R.draw_hands(cr, peek, cheering, PX, PS)
    if found:
        R.confetti(cr, t, t_reveal + 0.05, qx, qy, seed=L["seed"] % 997, spread=800)
    if register:
        R.sfx(start + t_reveal, "pebble_gasp", 0.9, 0.5)
        R.sfx(start + t_reveal + 0.08, "ding", 0.8, (qx - 540) / 700)
        R.sfx(start + t_reveal + 0.05, "sparkle", 0.6, (qx - 540) / 700)
        R.sfx(start + t_reveal + 0.15, "pop_big", 0.7, 0.0)
        R.sfx(start + t_reveal + 0.32, "pebble_yay", 0.95, 0.5)
    cr.restore()
    R.draw_timer(cr, t, T, t_reveal, t_out, start, register)


# ---------------------------------------------------------------- YouTube text
TITLES = [
    "What Comes Next? {e} Pattern Puzzle #{n} for Kids | Puzzle Pebbles",
    "Can You Finish the Pattern? {e} What Comes Next? #{n} | Puzzle Pebbles",
    "Pattern Puzzles for Kids {e} Find What Comes Next! #{n} | Puzzle Pebbles",
    "Look and Think! {e} What Comes Next? Kids Brain Game #{n} | Puzzle Pebbles",
]


def metadata(n):
    levels = plan(n)
    emo = "".join(items.NAMES[L["kind"]][1] for L in levels)
    title = TITLES[(n - 1) % len(TITLES)].format(e=emo, n=n)
    marks = ["🟢", "🟠", "🔴"]
    lines = [f"What Comes Next? #{n}: three pattern puzzles with Pebble. Look at the pictures and find what comes next before the timer runs out!", ""]
    for i, L in enumerate(levels):
        lines.append(f"{marks[i]} Level {i + 1} ({L['diff'].lower()}): finish the pattern")
    lines += ["", "Say the pattern out loud together, like 'apple, star, apple, star...'. Pause the video if you need more time.",
              "No reading needed: made for kids ages 4 to 8.", "",
              "Answers for grown-ups: " + ", ".join(f"Level {i + 1}: {items.NAMES[L['kind']][0]}" for i, L in enumerate(levels)),
              "", "New puzzles every day on Puzzle Pebbles.", "",
              "#shorts #patterns #puzzlesforkids #brainteasers #kidslearning"]
    tags = ["patterns for kids", "what comes next", "pattern puzzle", "finish the pattern", "kids brain games",
            "puzzles for kids", "preschool learning", "kindergarten math", "logic for kids", "kids games",
            "puzzle pebbles", "pebble"]
    return dict(series="what-comes-next", episode=n, title=title[:100], description="\n".join(lines), tags=tags,
                levels=[dict(unit=L["unit"], answer=items.NAMES[L["kind"]][0]) for L in levels])
