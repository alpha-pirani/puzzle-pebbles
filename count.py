"""Count It! Shorts: "How many apples?" in three levels, easy to hard. Uses the scenes and helpers in render.py."""
import math
import random

import items
import render as R

INTRO = [("LET'S", 118), ("COUNT", 190), ("IT!", 230)]
OUTRO = ["How many", "did you get?"]
STYLE = [
    dict(T=6, label="LEVEL 1", diff="EASY", col="#22C55E", key="easy", n=(3, 5), kinds=1, per=(3, 4)),
    dict(T=7, label="LEVEL 2", diff="MEDIUM", col="#FF9F1C", key="medium", n=(5, 7), kinds=2, per=(3, 4)),
    dict(T=8, label="LEVEL 3", diff="HARD", col="#FF4D6D", key="hard", n=(7, 10), kinds=3, per=(3, 4)),
]
KINDS = ["balloon", "fish", "star", "apple", "car", "ladybug", "flower", "cupcake", "sun", "mushroom",
         "icecream", "chick", "umbrella", "heart"]
STEP = 0.28   # seconds between counted items in the reveal
PLURAL = dict(balloon="balloons", fish="fish", star="stars", apple="apples", car="cars", ladybug="ladybugs",
              flower="flowers", cupcake="cupcakes", sun="suns", mushroom="mushrooms", icecream="ice creams",
              chick="chicks", umbrella="umbrellas", heart="hearts")


def _scatter(rng, count, size):
    """Positions inside the card, kept apart so nothing overlaps."""
    x, y, w, h = R.CARD
    pad = 24 + size * 0.42
    pts, tries = [], 0
    min_d = size * 0.86
    while len(pts) < count:
        tries += 1
        if tries > 20000:          # very crowded: shrink the spacing a little and try again
            min_d *= 0.95; tries = 0
        px, py = rng.uniform(x + pad, x + w - pad), rng.uniform(y + pad, y + h - pad)
        if all(math.hypot(px - a, py - b) >= min_d for a, b in pts):
            pts.append((px, py))
    return pts


def _choices(n):
    out, prev = [], set()
    for e in range(1, n + 1):
        rng = random.Random(104729 * e + 3)
        used, levels = set(), []
        for st in STYLE:
            opts = [k for k in KINDS if k not in used and k not in prev] or [k for k in KINDS if k not in used]
            target = rng.choice(sorted(opts)); used.add(target)
            others = [k for k in KINDS if k != target]
            dk = rng.sample(sorted(others), st["kinds"])
            N = rng.randint(*st["n"])
            dist = [k for k in dk for _ in range(rng.randint(*st["per"]))]
            levels.append((target, N, dist, rng.randrange(1 << 30)))
        prev = {lv[0] for lv in levels}
        out.append(levels)
    return out


def make_level(st, target, N, dist, seed, ep_seed, label=None):
    rng = random.Random(seed)
    total = N + len(dist)
    size = max(120.0, min(240.0, 760 / math.sqrt(total) * 0.98))
    pts = _scatter(rng, total, size)
    kinds = [target] * N + dist
    rng.shuffle(kinds)
    objs = [dict(kind=k, x=p[0], y=p[1], rot=rng.uniform(-0.25, 0.25), target=(k == target)) for k, p in zip(kinds, pts)]
    # count in reading order: row by row, left to right
    order = sorted([o for o in objs if o["target"]], key=lambda o: (int(o["y"] // (size * 0.75)), o["x"]))
    for i, o in enumerate(order):
        o["num"] = i + 1
    L = {k: st[k] for k in ("T", "label", "diff", "col")}
    if label:
        L["label"] = label
    L.update(kind=target, answer=N, objs=objs, size=size, seed=ep_seed, n=3, fn=(draw_level, level_len))
    return L


def random_level(rng, st, avoid=(), label=None, ep_seed=0):
    opts = [k for k in KINDS if k not in avoid] or KINDS
    target = rng.choice(sorted(opts))
    dk = rng.sample(sorted(k for k in KINDS if k != target), st["kinds"])
    N = rng.randint(*st["n"])
    dist = [k for k in dk for _ in range(rng.randint(*st["per"]))]
    return make_level(st, target, N, dist, rng.randrange(1 << 30), ep_seed, label)


def plan(n):
    return [make_level(st, target, N, dist, seed, n) for st, (target, N, dist, seed) in zip(STYLE, _choices(n)[n - 1])]


def level_len(L):
    return 1.2 + L["T"] + 0.3 + L["answer"] * STEP + 1.9 + 0.45


def _question(cr, L, k):
    """'How many [picture]?' so children who cannot read still understand."""
    if k <= 0.001:
        return
    cr.save(); cr.translate(500, 340); cr.scale(k, k)
    cr.select_font_face(R.FONT, 0, 1); cr.set_font_size(82)
    w1 = cr.text_extents("How many")[2]; wq = cr.text_extents("?")[2]
    icon = 118
    total = w1 + 18 + icon + 6 + wq
    x0 = -total / 2
    R.text(cr, "How many", x0 + w1 / 2, 0, 82, R.NAVY)
    cr.save(); cr.translate(x0 + w1 + 18 + icon / 2, 2); items.draw(L["kind"], cr, icon); cr.restore()
    R.text(cr, "?", x0 + w1 + 18 + icon + 6 + wq / 2, 0, 82, R.NAVY)
    cr.restore()


def draw_level(cr, L, t, start, register):
    T = L["T"]; dur = level_len(L)
    t_reveal = 1.2 + T; t_out = dur - 0.45
    t_done = t_reveal + 0.3 + L["answer"] * STEP
    off = R.card_offset(t, t_out)
    if register:
        R.sfx(start, "whoosh", 0.7, 0.4)
        R.sfx(start + t_out, "whoosh_out", 0.6, -0.4)
    if R.DRAW_BG:
        R.background(cr, start + t)
    R.draw_header(cr, L, t, t_out, start, register)
    if t < t_done:
        _question(cr, L, R.popk(t, 0.3))
    else:
        k = R.popk(t, t_done) * (1 - R.in_back((t - t_out) / 0.45) if t > t_out else 1)
        word = PLURAL[L["kind"]].upper() if L["answer"] != 1 else L["kind"].upper()
        R.text(cr, "%d %s!" % (L["answer"], word), 495, 340, 96 if len(word) < 9 else 80, R.GREEN, outline=R.WHITE, ow=16, scale=k)
    cr.save(); cr.translate(off, 0)
    x, y, w, h = R.CARD
    peek, cheering, PX, PS = R.draw_peek(cr, t, start, t_reveal, (x + w / 2, y + h / 2), register)
    R.draw_card(cr)
    objs = L["objs"]; size = L["size"]
    for i, o in enumerate(objs):
        t_in = 0.5 + 0.7 * i / len(objs)
        if register:
            R.sfx(start + t_in, "pop%d" % (i % 6), 0.3, (o["x"] - 540) / 700)
        k = R.popk(t, t_in, 0.3)
        if k <= 0:
            continue
        bob = 4 * math.sin((start + t) * 2.4 + i * 1.3)
        alpha, sc = 1.0, k
        if t >= t_reveal:
            if o["target"]:
                tc = t_reveal + 0.3 + (o["num"] - 1) * STEP
                if t >= tc:
                    sc = 1 + 0.18 * math.sin(min(1, (t - tc) / 0.25) * math.pi) + 0.06
            else:
                alpha = 1 - 0.75 * R.out_cubic((t - t_reveal) / 0.35)
        cr.save(); cr.translate(o["x"], o["y"] + bob); cr.rotate(o["rot"]); cr.scale(sc, sc)
        if alpha < 1:
            cr.push_group(); items.draw(o["kind"], cr, size); cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
        else:
            items.draw(o["kind"], cr, size)
        cr.restore()
    # number badges, one by one
    for o in objs:
        if not o["target"]:
            continue
        tc = t_reveal + 0.3 + (o["num"] - 1) * STEP
        if register:
            R.sfx(start + tc, "cnt%d" % min(o["num"] - 1, 11), 0.8, (o["x"] - 540) / 700)
        kb = R.popk(t, tc, 0.25)
        if kb > 0:
            bx, by = o["x"] + size * 0.32, o["y"] - size * 0.32
            cr.save(); cr.translate(bx, by); cr.scale(kb, kb)
            cr.set_source_rgb(1, 1, 1); cr.arc(0, 0, 34, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgb(*R.GREEN); cr.arc(0, 0, 28, 0, 2 * math.pi); cr.fill()
            R.text(cr, str(o["num"]), 0, 1, 36, R.WHITE)
            cr.restore()
    R.draw_hands(cr, peek, cheering, PX, PS)
    if t >= t_done:
        R.confetti(cr, t, t_done, x + w / 2, y + h / 2, n=56, seed=L["seed"] * 11 + L["answer"], spread=760)
    if register:
        R.sfx(start + t_reveal, "pebble_gasp", 0.8, 0.5)
        R.sfx(start + t_done, "ding", 0.8, 0.0)
        R.sfx(start + t_done + 0.05, "sparkle", 0.6, 0.0)
        R.sfx(start + t_done + 0.2, "pebble_yay", 0.95, 0.5)
    cr.restore()
    R.draw_timer(cr, t, T, t_reveal, t_out, start, register)


TITLES = [
    "How Many Can You Count? {e} Counting Puzzle #{n} for Kids | Puzzle Pebbles",
    "Let's Count with Pebble! {e} Easy to Hard Counting Game #{n} | Puzzle Pebbles",
    "Count It! {e} How Many {p}? Kids Counting Puzzle #{n} | Puzzle Pebbles",
    "Counting Challenge {e} Can You Count Them All? #{n} | Puzzle Pebbles",
]


def metadata(n):
    levels = plan(n)
    emo = "".join(items.NAMES[L["kind"]][1] for L in levels)
    p = PLURAL[levels[0]["kind"]].title()
    title = TITLES[(n - 1) % len(TITLES)].format(e=emo, n=n, p=p)
    marks = ["🟢", "🟠", "🔴"]
    lines = [f"Count It! #{n}: three counting puzzles with Pebble. Count the pictures before the timer runs out!", ""]
    for i, L in enumerate(levels):
        lines.append(f"{marks[i]} Level {i + 1} ({L['diff'].lower()}): how many {PLURAL[L['kind']]}?")
    lines += ["", "Point at each picture and count out loud together. Pause the video if you need more time.",
              "No reading needed: made for kids ages 4 to 8.", "",
              "Answers for grown-ups: " + ", ".join(f"Level {i + 1}: {L['answer']}" for i, L in enumerate(levels)),
              "", "New puzzles every day on Puzzle Pebbles.", "",
              "#shorts #counting #countingforkids #puzzlesforkids #learnnumbers"]
    tags = ["counting for kids", "count with me", "how many", "counting game", "learn to count", "numbers for kids",
            "puzzles for kids", "preschool learning", "kindergarten math", "kids games", "puzzle pebbles", "pebble"] + \
           ["count the " + PLURAL[L["kind"]] for L in levels]
    return dict(series="count-it", episode=n, title=title[:100], description="\n".join(lines), tags=tags,
                levels=[dict(kind=L["kind"], answer=L["answer"]) for L in levels])
