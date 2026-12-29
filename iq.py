"""Kids IQ Quiz: the weekly long video (1920x1080, about 11 minutes, 60 picture questions, easy to hard).
Eight kinds of questions take turns, so no two in a row are alike. Pictures come from pics.py."""
import math
import random

import cairocffi as cairo

import marathon as M
import pics
import render as R
from art import THEMES_IQ as THEMES
from art import glow, pattern, rich

W, H = 1920, 1080
hexc, NAVY, WHITE, GREEN = R.hexc, R.NAVY, R.WHITE, R.GREEN
STAGES = [("EASY", "#22C55E", 6.0), ("MEDIUM", "#FF9F1C", 7.0), ("HARD", "#FF4D6D", 8.0)]
PER = 20
LEAD, SHOW, LOOK = 0.7, 2.6, 3.6
KINDS = ["shadow", "odd", "count", "pattern", "zoom", "missing", "add", "pair"]
# topics that could be mixed up are in one group and never meet in an "odd one" question
GROUP = dict(wild=0, farm=0, sea=0, bird=0, bug=0, nature=0, fruit=1, veg=1, food=1, home=2, school=2, toy=2, music=2, clothes=3, vehicle=4)
PLURAL = dict(wild="ANIMALS", farm="ANIMALS", sea="SEA ANIMALS", bird="BIRDS", bug="BUGS", fruit="FRUITS", veg="VEGETABLES", food="FOOD",
              home="HOME THINGS", school="SCHOOL THINGS", toy="TOYS", music="INSTRUMENTS", clothes="CLOTHES", vehicle="VEHICLES", nature="IN NATURE")
PAIRS = [("honeybee", "honey-pot"), ("dog", "bone"), ("spider", "spider-web"), ("key", "door"), ("cow", "glass-of-milk"), ("monkey", "banana"),
         ("rabbit", "carrot"), ("mouse", "cheese-wedge"), ("rooster", "egg"), ("pencil", "notebook"), ("eagle", "nest-with-eggs"),
         ("rocket", "crescent-moon"), ("sailboat", "droplet"), ("paintbrush", "crayon"), ("drum", "maracas")]
SAY = {"honey-pot": "honey", "bone": "bone", "spider-web": "web", "glass-of-milk": "milk", "egg": "egg", "nest-with-eggs": "nest", "droplet": "water"}
MANY = {"mouse": "mice", "cherries": "cherries", "sheep": "sheep", "fish": "fish", "octopus": "octopuses", "strawberry": "strawberries",
        "butterfly": "butterflies", "fly": "flies", "peach": "peaches", "cherry": "cherries", "bus": "buses", "broccoli": "broccoli"}
QS, EP = [], {"n": 1}


def name(k):
    return SAY.get(k) or pics.NAME.get(k, k)


def many(k):
    w = name(k)
    return MANY.get(w, w if w.endswith("s") else w + "s")


# ---------------------------------------------------------------- questions
def _numbers(rng, a):
    o = {a}
    while len(o) < 3:
        x = a + rng.choice((-2, -1, 1, 2))
        if x > 0:
            o.add(x)
    return sorted(o)


def make(rng, kind, stage, used, seen):
    topics = list(pics.ITEMS)

    def fresh(t, c, shadow=False):
        pool = [k for k in pics.ITEMS[t] if not (shadow and pics.NAME[k] in pics.ROUND)]
        rng.shuffle(pool); pool.sort(key=lambda k: k in used)
        return pool[:c]
    q = dict(kind=kind, stage=stage)
    few = min(seen.get(x, 0) for x in topics)          # every topic gets its turn
    t = rng.choice([x for x in topics if seen.get(x, 0) == few])
    if kind in ("shadow", "zoom"):
        o = fresh(t, 3, True)
        q.update(ask=("WHOSE SHADOW ", "IS IT?") if t in ("wild", "farm", "sea", "bird", "bug") and kind == "shadow" else ("WHAT ", "IS IT?"), pic=o[0], opts=o, ans=o[0], say=name(o[0]))
    elif kind == "odd":
        t2 = rng.choice([x for x in topics if GROUP[x] != GROUP[t]])
        o = fresh(t, 3) + fresh(t2, 1)
        q.update(ask=("WHICH ONE IS ", "DIFFERENT?"), opts=o, ans=o[3], say="the others are " + PLURAL[t].lower() if t != "nature" else "the others are in nature")
    elif kind == "count":
        k = fresh(rng.choice(["fruit", "wild", "farm", "sea", "bird", "bug", "food"]), 1)[0]
        c = rng.randint(*((3, 5), (6, 9), (10, 14))[stage])
        q.update(ask=("HOW MANY ", many(k).upper() + "?"), pic=k, n=c, opts=_numbers(rng, c), ans=c, say="%d %s" % (c, many(k)))
    elif kind == "add":
        k = fresh(rng.choice(["fruit", "farm", "sea", "bird", "food", "vehicle"]), 1)[0]
        a = rng.randint(1, (2, 4, 5)[stage]); b = rng.randint(1, (2, 3, 5)[stage])
        q.update(ask=("ADD THEM ", "UP!"), pic=k, n=(a, b), opts=_numbers(rng, a + b), ans=a + b, say="%d + %d = %d" % (a, b, a + b))
    elif kind == "pattern":
        o = fresh(t, 3)
        unit = rng.choice((["AB"], ["AAB", "ABB", "ABC"], ["ABAC", "AABC", "AABB"])[stage])
        ln = (5, 6, 7)[stage]
        seq = [o["ABC".index(unit[i % len(unit)])] for i in range(ln + 1)]
        q.update(ask=("WHAT COMES ", "NEXT?"), seq=seq[:-1], opts=o, ans=seq[-1], say=name(seq[-1]))
    elif kind == "missing":
        o = fresh(t, (3, 4, 5)[stage] + 2)
        shown = o[:-2]
        q.update(ask=("WHAT IS ", "MISSING?"), seq=shown, opts=[shown[0], o[-1], o[-2]], ans=shown[0], say=name(shown[0]))
        rng.shuffle(q["seq"])
    else:
        left = [p for p in PAIRS if p[0] not in used] or PAIRS
        a, b = rng.choice(left)
        bad = [k for tt in ("vehicle", "music", "clothes", "toy") for k in pics.ITEMS[tt] if k not in (a, b)]
        if a == "drum":
            bad = [k for k in bad if k not in pics.ITEMS["music"]]
        q.update(ask=("WHAT GOES WITH THE ", name(a).upper() + "?"), pic=a, opts=[b] + rng.sample(bad, 2), ans=b, say="%s and %s" % (name(a), name(b)))
        used.add(a)
    if kind not in ("count", "add", "pair"):
        q["topic"] = t
    if kind not in ("count", "add"):
        q["opts"] = list(q["opts"]); rng.shuffle(q["opts"])
        used.update(q["opts"] if kind != "pair" else [])
    else:
        used.add(q["pic"])
    return q


def plan(n):
    rng = random.Random(104729 * n + 3)
    used, out, last, answers, seen = set(), [], None, set(), {}
    for stage in range(3):
        bag = []
        while len(bag) < PER:
            r = KINDS[:]; rng.shuffle(r)
            if (bag[-1] if bag else last) == r[0]:
                r.append(r.pop(0))
            bag += r
        for kind in bag[:PER]:
            if len(used) > 120:
                used.clear()
            for _ in range(60):          # no picture is the answer twice
                u = set(used)
                q = make(rng, kind, stage, u, seen)
                key = (kind if kind in ("count", "add") else "", q["pic"] if kind in ("count", "add") else q["ans"])
                if key not in answers:
                    break
            answers.add(key); used = u
            if "topic" in q:
                seen[q["topic"]] = seen.get(q["topic"], 0) + 1
            out.append(q)
        last = bag[PER - 1]
    return out


def setup(n):
    EP["n"] = n
    QS[:] = plan(n)


# ---------------------------------------------------------------- drawing
_bg = {}


def bg(cr, i):
    i %= len(THEMES)
    if i not in _bg:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        glow(c, W, H, THEMES[i][2], THEMES[i][3], 960, 660, 1150); pattern(c, W, H, .10, 190, i + 2)
        c.set_source_rgba(.03, .05, .2, .25); c.rectangle(0, 0, W, 184); c.fill()
        g = cairo.LinearGradient(0, 0, 0, 170); g.add_color_stop_rgb(0, *hexc(THEMES[i][0])); g.add_color_stop_rgb(1, *hexc(THEMES[i][1]))
        c.set_source(g); c.rectangle(0, 0, W, 170); c.fill()
        _bg[i] = s
    cr.set_source_surface(_bg[i]); cr.paint()


def box(cr, x, y, w, h, col=WHITE, r=46):
    cr.set_source_rgba(.03, .05, .2, .22); R.rrect(cr, x, y + 12, w, h, r); cr.fill()
    cr.set_source_rgb(*col); R.rrect(cr, x, y, w, h, r); cr.fill()


def row(cr, ks, cx, cy, size, gap, t, t0=.15, hide=None):
    for j, k in enumerate(ks):
        z = R.popk(t, t0 + j * .07, .3)
        if z > 0 and k != hide:
            pics.draw(cr, k, size * z, cx + (j - (len(ks) - 1) / 2) * gap, cy)


def prompt(cr, q, t, tr, found):
    kind = q["kind"]
    if kind == "odd":
        return
    x, w = 460, 1000
    if kind in ("shadow", "zoom", "pair"):
        x, w = 735, 450
    box(cr, x, 215, w, 380)
    cx, cy = 960, 405
    if kind == "shadow":
        (pics.draw if found else pics.shadow)(cr, q["pic"], 320, cx, cy)
    elif kind == "pair":
        pics.draw(cr, q["pic"], 310, cx, cy + 6 * math.sin(t * 3))
    elif kind == "zoom":
        if found:
            pics.draw(cr, q["pic"], 320, cx, cy)
        else:
            z = 3.4 - 1.2 * R.clamp((t - LEAD) / (tr - LEAD))
            cr.save(); R.rrect(cr, x + 22, 237, w - 44, 336, 34); cr.clip(); cr.set_source_rgb(*hexc("#EAF4FF")); cr.paint()
            dx, dy = pics.detail(q["pic"], .4)
            pics.draw(cr, q["pic"], 320 * z, cx - dx * 320 * z, cy - dy * 320 * z); cr.restore()
    elif kind == "count":
        c = q["n"]; cols = c if c <= 5 else (c + 1) // 2; size = min(170, 920 / cols * .92)
        for j in range(c):
            r = 0 if c <= 5 else j // cols
            inrow = cols if r == 0 else c - cols
            z = R.popk(t, .1 + j * .03, .3)
            if z > 0:
                pics.draw(cr, q["pic"], size * z, cx + ((j - r * cols) - (inrow - 1) / 2) * 920 / cols, cy if c <= 5 else cy - 92 + r * 184)
    elif kind == "add":
        a, b = q["n"]; m = max(a, b); size = 150 if m <= 2 else 118
        for side, c in ((-1, a), (1, b)):
            cols = 1 if c == 1 else 2 if c <= 4 else 3
            rows = (c + cols - 1) // cols
            for j in range(c):
                inrow = min(cols, c - j // cols * cols)
                pics.draw(cr, q["pic"], size * R.popk(t, .1 + j * .05, .3), cx + side * 260 + (j % cols - (inrow - 1) / 2) * size * 1.08, cy + (j // cols - (rows - 1) / 2) * size * 1.12)
        R.text(cr, "+", cx, cy, 170, hexc("#FF4D6D"))
    elif kind == "pattern":
        n = len(q["seq"]) + 1; gap = 940 / n; size = gap * .84
        row(cr, q["seq"], cx - gap / 2, cy, size, gap, t)
        px = cx + (n - 1) / 2 * gap
        if found:
            pics.draw(cr, q["ans"], size * 1.1, px, cy)
        else:
            cr.new_path(); cr.arc(px, cy, size * .5, 0, 7); cr.set_source_rgb(*hexc("#FF4D6D")); cr.set_line_width(7); cr.set_dash([16, 12], t * 30); cr.stroke(); cr.set_dash([])
            R.text(cr, "?", px, cy, size * .75, hexc("#FF4D6D"))
    elif kind == "missing":
        gap = 920 / len(q["seq"]); size = min(230, gap * .88); gone = t > LEAD + LOOK and not found
        row(cr, q["seq"], cx, cy, size, gap, t, hide=q["ans"] if gone else None)
        j = q["seq"].index(q["ans"]); px = cx + (j - (len(q["seq"]) - 1) / 2) * gap
        if gone:
            R.text(cr, "?", px, cy, size * .8, hexc("#FF4D6D"), scale=R.popk(t, LEAD + LOOK, .3))


def times(q):
    think = STAGES[q["stage"]][2] + (LOOK if q["kind"] == "missing" else 0)
    return LEAD + think, LEAD + think + SHOW


def question(i):
    q = QS[i]
    tr, dur = times(q)
    stage, scol, _ = STAGES[q["stage"]]
    t0 = LEAD + (LOOK if q["kind"] == "missing" else 0)      # the clock starts here

    def fn(cr, t, start, register):
        if register:
            R.sfx(start, "whoosh", .5, .3); R.sfx(start + .25, "pop_big", .4)
            if i % 4 == 1:
                R.sfx(start + 1.2, "pebble_hmm", .7, -.6)
            if q["kind"] == "missing":
                R.sfx(start + t0, "pop", .8)
            for k in range(3):
                R.sfx(start + tr - 3 + k, "tick_hi" if k == 2 else "tick", .4)
            R.sfx(start + tr, "ding", .75); R.sfx(start + tr + .03, "sparkle", .45)
            if i % 2 == 0:
                R.sfx(start + tr + .3, "pebble_yay", .75, -.6)
            return
        found = t >= tr
        bg(cr, i)
        look = q["kind"] == "missing" and t < t0
        ask = ("LOOK AND ", "REMEMBER!") if look else q["ask"]
        rich(cr, [(ask[0], "#FFFFFF"), (ask[1], "#FFE14D")], 960, 88, 118, 1330, ow=.17)
        # question number and stage
        cr.set_source_rgb(1, 1, 1); R.rrect(cr, 30, 38, 200, 94, 47); cr.fill(); R.text(cr, "%d/%d" % (i + 1, len(QS)), 130, 86, 52, NAVY)
        cr.set_source_rgb(*hexc(scol)); R.rrect(cr, W - 250, 38, 220, 94, 47); cr.fill_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(6); cr.stroke()
        R.text(cr, stage, W - 140, 86, 46, WHITE)
        prompt(cr, q, t, tr, found)
        # answers
        n = len(q["opts"]); alone = q["kind"] == "odd"
        w, h, y = (330, 420, 262) if alone else (290, 290, 640)
        for j, o in enumerate(q["opts"]):
            z = R.popk(t, .2 + j * .1, .35) if not look else 0
            if q["kind"] == "missing" and not look:
                z = R.popk(t, t0 + .1 + j * .1, .35)
            if z <= 0:
                continue
            right = o == q["ans"]
            x = 960 + (j - (n - 1) / 2) * (w + 50)
            sc = z * (1 + .1 * R.popk(t, tr, .35) if found and right else .94 if found else 1)
            cr.save(); cr.translate(x, y + h / 2); cr.scale(sc, sc)
            if found and not right:
                cr.push_group()
            if found and right:
                cr.set_source_rgb(*GREEN); R.rrect(cr, -w / 2 - 16, -h / 2 - 16, w + 32, h + 32, 60); cr.fill()
            box(cr, -w / 2, -h / 2, w, h)
            if isinstance(o, int):
                R.text(cr, str(o), 0, 6, 190, hexc(("#3D9BFF", "#FF4D6D", "#7A4DF2")[j]))
            else:
                pics.draw(cr, o, w * .74, 0, 8)
            cr.new_path(); cr.arc(-w / 2 + 22, -h / 2 + 22, 42, 0, 7); cr.set_source_rgb(*hexc("#FFD93B")); cr.fill_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(7); cr.stroke()
            R.text(cr, "ABCD"[j], -w / 2 + 22, -h / 2 + 23, 54, NAVY)
            if found and not right:
                cr.pop_group_to_source(); cr.paint_with_alpha(.45)
            cr.restore()
        # clock, then the answer in words
        if found:
            rich(cr, [(q["say"].upper() + "!", "#FFFFFF")], 960, 1012, 84 * R.clamp(R.popk(t, tr + .1, .3), .05, 1.2), 1150, ow=.2)
        elif not look:
            p = R.clamp(1 - (t - t0) / (tr - t0))
            cr.set_source_rgba(1, 1, 1, .45); R.rrect(cr, 590, 988, 780, 44, 22); cr.fill()
            cr.set_source_rgb(*hexc("#22C55E" if p > .5 else "#FFC233" if p > .25 else "#FF4D6D")); R.rrect(cr, 590, 988, max(44, 780 * p), 44, 22); cr.fill()
            cr.new_path(); cr.arc(560, 1010, 48, 0, 7); cr.set_source_rgb(*NAVY); cr.fill(); R.text(cr, str(max(1, math.ceil(p * (tr - t0)))), 560, 1011, 62, WHITE)
        j = 45 * abs(math.sin((t - tr) * 5.2)) if found and t - tr < 1.2 else 0
        R.pebble2(cr, 200, 895 - j, 1.4, start + t + 1, "cheer" if found else "think" if i % 2 else "search", (.7, -.3), "up" if found else "side", 0.0 if i % 2 or found else 1.0)
        if found:
            x = 960 + (q["opts"].index(q["ans"]) - (n - 1) / 2) * (w + 50)
            R.confetti(cr, t, tr, x, y + h / 2, n=46, seed=i, spread=800)
    return ("q%02d" % (i + 1), dur, fn)


def intro(cr, t, start, register):
    if register:
        R.sfx(start, "whoosh", .6); R.sfx(start + .2, "pebble_logo", .85); R.sfx(start + 1.5, "msto_logo", .8); R.sfx(start + .1, "pop_big", .5)
        return
    M.background(cr, start + t)
    rich(cr, [("KIDS ", "#FFFFFF"), ("IQ ", "#FFE14D"), ("QUIZ", "#FFFFFF")], 960, 250, 290, ow=.18)
    rich(cr, [("%d QUESTIONS" % len(QS), "#FFFFFF")], 960, 455, 120 * max(.05, R.popk(t, .25)), ow=.2)
    R.pebble2(cr, 640, 800 - 35 * abs(math.sin(t * 5)) * (t < 1.3), 2.1, start + t, "cheer", (.3, 0), "wave", 0.0, wave=t)
    M.msto(cr, 1270, 835, .60, "happy", start + t)


def checkpoint(k):
    def fn(cr, t, start, register):
        if register:
            R.sfx(start, "whoosh", .5); R.sfx(start + .3, "sparkle2", .5); R.sfx(start + .5, "msto_yay", .8, .4)
            return
        M.background(cr, start + t)
        rich(cr, [("GREAT JOB!", "#FFE14D")], 960, 270, 230, ow=.18)
        rich(cr, [("NEXT: ", "#FFFFFF"), (STAGES[k][0], STAGES[k][1])], 960, 470, 130 * max(.05, R.popk(t, .3)), ow=.2)
        R.pebble2(cr, 640, 800, 2.0, start + t, "cheer", (.3, 0), "up", 0.0)
        M.msto(cr, 1270, 845, .58, "happy", start + t)
        R.confetti(cr, t, .3, 960, 500, n=80, seed=k, spread=1300)
    return ("check%d" % k, 3.2, fn)


def outro(cr, t, start, register):
    if register:
        R.sfx(start, "whoosh", .5); R.sfx(start + .3, "sparkle2", .6); R.sfx(start + .4, "pebble_yay", .85); R.sfx(start + 1.6, "msto_yay", .8)
        return
    M.background(cr, start + t)
    rich(cr, [("YOU DID ", "#FFFFFF"), ("IT!", "#FFE14D")], 960, 240, 250, ow=.18)
    R.text(cr, "How many did you get?", 960, 450, 110, NAVY, scale=R.popk(t, .3))
    R.pebble2(cr, 640, 800, 2.0, start + t, "cheer", (.3, 0), "up", 0.0)
    M.msto(cr, 1270, 845, .58, "happy", start + t)
    R.confetti(cr, t, .3, 960, 500, n=90, seed=9, spread=1400)


def build_scenes():
    sc = [("intro", 3.2, intro)]
    for i in range(len(QS)):
        if i and i % PER == 0:
            sc.append(checkpoint(i // PER))
        sc.append(question(i))
    return sc + [("outro", 5.0, outro)]


register_all, render_scene = R.register_all, M.render_scene


def still(time_abs, path):
    start = 0.0
    for _, dur, fn in build_scenes():
        if time_abs < start + dur:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
            fn(cr, time_abs - start, start, False); R.watermark(cr, W, H); s.write_to_png(path); return
        start += dur


# ---------------------------------------------------------------- YouTube text
TITLES = ["Kids IQ Quiz #{n} 🧠 {c} Fun Picture Questions with Answers | Puzzle Pebbles",
          "Can You Answer All {c}? 🧠 Kids Brain Quiz #{n}, Easy to Hard | Puzzle Pebbles",
          "{c} Brain Teasers for Kids 🧩 Kids IQ Quiz #{n} with Answers | Puzzle Pebbles",
          "Are You a Smart Kid? 🌟 Picture IQ Quiz for Kids #{n} | Puzzle Pebbles"]


def metadata(n):
    setup(n)
    starts, t = {}, 0.0
    for nm, d, _ in build_scenes():
        starts[nm] = t; t += d
    c = len(QS)
    title = TITLES[(n - 1) % 4].format(n=n, c=c)
    desc = [f"Kids IQ Quiz #{n}: {c} picture questions with Pebble and Msto the fox, from easy to hard!", "",
            "Find the shadow, spot what is different, count, add, finish the pattern, remember what is missing and find what goes together.",
            "Every question has a short thinking time, then the answer. No talking and no music, just playful sounds. Made for kids ages 4 to 8.", "",
            "0:00 Let's go!", M._fmt(starts["q01"] + 0.9) + " Easy questions", M._fmt(starts["check1"] + 0.9) + " Medium questions",
            M._fmt(starts["check2"] + 0.9) + " Hard questions", M._fmt(starts["outro"] + 0.9) + " You did it!", "",
            "Pause any time if your child needs more time. New Kids IQ Quiz every Saturday.", "",
            "#quizforkids #kidsiq #brainteasers #puzzlesforkids #kidslearning"]
    tags = ["kids iq quiz", "quiz for kids", "iq test for kids", "brain teasers for kids", "kids general knowledge", "picture quiz for kids",
            "guess the picture", "odd one out", "what comes next", "counting for kids", "brain games for kids", "preschool learning",
            "kindergarten learning", "educational videos for kids", "puzzle pebbles"]
    return dict(series="iq-quiz", episode=n, title=title[:100], description="\n".join(desc), tags=tags, seconds=round(t, 1), levels=c)
