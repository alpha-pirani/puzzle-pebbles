"""Puzzle Marathon: the weekly long video, 1920x1080. About 36 levels of Odd One Out and Count It,
easy to hard, with Pebble on the card and Msto cheering beside it. Sound effects only."""
import math
import os
import random
import subprocess
import sys

import cairocffi as cairo

import count
import items
import render as R

W, H, FPS = 1920, 1080, 30
K = 0.725                      # portrait level -> landscape
TX, TY = 960 - 540 * K, 40 - 120 * K
STAGES = [("EASY", "#22C55E", 10), ("MEDIUM", "#FF9F1C", 12), ("HARD", "#FF4D6D", 14)]
LEVELS = []
INTRO_LEN, CHECK_LEN, OUTRO_LEN = 5.0, 3.4, 6.0
EP = {"n": 1}


# ---------------------------------------------------------------- plan
def _odd_level(rng, diff_key, label, seed, avoid):
    import episode
    st = {"easy": episode.LEVEL_STYLE[0], "medium": episode.LEVEL_STYLE[1], "hard": episode.LEVEL_STYLE[2]}[diff_key]
    opts = [k for k in items.ODD if items.ODD[k][diff_key] and k not in avoid]
    k = rng.choice(sorted(opts))
    L = {key: st[key] for key in ("n", "T", "diff", "col")}
    L.update(label=label, kind=k, odd_type=rng.choice(items.ODD[k][diff_key]), odd=rng.randrange(st["n"] ** 2), seed=seed)
    return L


def plan(n):
    rng = random.Random(15485863 * n + 11)
    levels, num, prev = [], 0, set()
    for si, (diff, col, cnt) in enumerate(STAGES):
        key = diff.lower()
        for j in range(cnt):
            num += 1
            label = "LEVEL %d" % num
            if num % 2:
                L = _odd_level(rng, key, label, n * 100 + num, prev)
            else:
                L = count.random_level(rng, count.STYLE[si], prev, label, n * 100 + num)
            prev = {L["kind"]}
            levels.append(L)
    return levels


def setup(n):
    EP["n"] = n
    LEVELS[:] = plan(n)


# ---------------------------------------------------------------- drawing
_bg = None
def background(cr, t):
    global _bg
    if _bg is None:
        _bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(_bg)
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *R.hexc("#BFE6FF")); g.add_color_stop_rgb(1, *R.hexc("#FFF3D6"))
        c.set_source(g); c.paint()
        c.set_source_rgba(1, 1, 1, 0.35)
        for yy in range(0, H + 80, 80):
            for xx in range(0, W + 80, 80):
                c.arc(xx + (40 if (yy // 80) % 2 else 0), yy, 7, 0, 2 * math.pi); c.fill()
    cr.set_source_surface(_bg); cr.paint()
    r = random.Random(11)
    for i in range(16):
        bx = r.uniform(0, W); sp = r.uniform(20, 50); rad = r.uniform(16, 50)
        by = (r.uniform(0, H) - t * sp) % (H + 200) - 100
        bx += 20 * math.sin(t * 0.8 + i)
        cr.set_source_rgba(1, 1, 1, 0.28); cr.arc(bx, by, rad, 0, 2 * math.pi); cr.fill()


_msto = {}
def msto(cr, x, y, s, mood, t, hop=0.0):
    import fox as F
    if mood not in _msto:
        _msto[mood] = F.fox(mood, (-0.45, 0.05))
    bob = 6 * math.sin(t * 2.2)
    cr.save(); cr.translate(x, y - bob - hop)
    cr.set_source_rgba(0.1, 0.2, 0.35, 0.12); R.ellipse(cr, 0, 245 * s / 0.42 * 0.42 + bob + hop, 150 * s / 0.42, 22 * s / 0.42); cr.fill()
    cr.scale(s, s); cr.set_source_surface(_msto[mood], -500, -600); cr.paint()
    cr.restore()


def logo(cr, x, y, k=1.0):
    cr.save(); cr.translate(x, y); cr.scale(k, k)
    R.text(cr, "PUZZLE", 0, -40, 64, R.hexc("#FF9A2E"), outline=R.NAVY, ow=12, rot=-0.04)
    R.text(cr, "MARATHON", 0, 30, 64, R.hexc("#FF4D6D"), outline=R.NAVY, ow=12, rot=0.03)
    cr.restore()


def progress(cr, done, total, t):
    """Left panel: the logo, which level we are on, and a bar."""
    logo(cr, 285, 190, 1.0)
    cr.save(); cr.translate(285, 470)
    R.rrect(cr, -190, -70, 380, 140, 40); cr.set_source_rgba(1, 1, 1, 0.85); cr.fill()
    R.text(cr, "%d / %d" % (done, total), 0, -8, 76, R.NAVY)
    R.text(cr, "puzzles", 0, 48, 34, R.hexc("#5A6B7B"))
    cr.restore()
    bx, by, bw = 110, 600, 350
    R.rrect(cr, bx, by, bw, 30, 15); cr.set_source_rgb(*R.hexc("#DCE6F2")); cr.fill()
    fw = bw * done / total
    if fw > 2:
        R.rrect(cr, bx, by, max(fw, 30), 30, 15); cr.set_source_rgb(*R.hexc("#4CD964")); cr.fill()
    # a row of stars for the stages
    for i, (diff, col, cnt) in enumerate(STAGES):
        lo = sum(c for _, _, c in STAGES[:i])
        cr.save(); cr.translate(165 + i * 120, 720); cr.rotate(0.1 * math.sin(t * 2 + i))
        if done >= lo + cnt:
            items.draw("star", cr, 110)
        else:
            cr.push_group(); items.draw("star", cr, 110); cr.pop_group_to_source(); cr.paint_with_alpha(0.25)
        cr.restore()
        R.text(cr, diff, 165 + i * 120, 790, 26, R.hexc(col))


def level_scene(i):
    L = LEVELS[i]
    draw_fn, len_fn = L.get("fn") or (R.draw_level, R.level_len)
    dur = len_fn(L)
    T = L["T"]
    t_reveal = 1.2 + T

    def fn(cr, t, start, register):
        background(cr, start + t)
        progress(cr, i + (1 if t >= t_reveal else 0), len(LEVELS), start + t)
        found = t >= t_reveal
        hop = max(0.0, math.sin(min(1, (t - t_reveal - 0.2) / 0.5) * math.pi)) * 50 if found else 0.0
        msto(cr, 1655, 640, 0.42, "happy" if found else "smile", start + t, hop)
        if register:
            R.sfx(start + 0.7, "msto_bip", 0.5, 0.6)
            R.sfx(start + 1.2 + T * 0.5, "msto_hmm", 0.35, 0.6)
            R.sfx(start + t_reveal + 0.12, "msto_gasp", 0.7, 0.6)
            R.sfx(start + t_reveal + 0.4, "msto_yay", 0.8, 0.6)
        cr.save(); cr.translate(TX, TY); cr.scale(K, K)
        draw_fn(cr, L, t, start, register)
        cr.restore()
    return ("level%02d" % (i + 1), dur, fn)


def intro(cr, t, start, register):
    background(cr, start + t)
    out = R.in_back((t - INTRO_LEN + 0.45) / 0.45) if t > INTRO_LEN - 0.45 else 0
    k1 = R.popk(t, 0.1, 0.35) * (1 - out)
    if k1 > 0.001:
        cr.save(); cr.translate(960, 330); cr.scale(k1 * 1.9, k1 * 1.9); logo(cr, 0, 0); cr.restore()
    k2 = R.popk(t, 0.9) * (1 - out)
    if k2 > 0:
        cr.save(); cr.translate(960, 560); cr.scale(k2, k2)
        R.rrect(cr, -440, -50, 880, 100, 50); cr.set_source_rgb(*R.NAVY); cr.fill()
        R.text(cr, "%d puzzles: find it & count it!" % len(LEVELS), 0, 0, 50, R.WHITE)
        cr.restore()
    if t > 0.6:
        pt = t - 0.6
        yy = 860 - 400 * (1 - R.out_cubic(pt / 0.35)) if pt < 0.35 else 860
        R.pebble2(cr, 640, yy + out * 600, 1.35, start + t, "cheer" if 1.0 < t < 2.2 else "idle", (0.3, -0.3), "wave", 0.0, wave=t * 9)
    if t > 1.1:
        pt = t - 1.1
        dx = 500 * (1 - R.out_cubic(pt / 0.5)) if pt < 0.5 else 0
        msto(cr, 1290 + dx, 760 + out * 600, 0.36, "happy" if t > 1.8 else "smile", start + t)
    if register:
        R.sfx(start + 0.1, "pop_big", 0.7, 0.0); R.sfx(start + 0.1, "thump", 0.8, 0.0)
        R.sfx(start + 0.6, "boing", 0.4, -0.3)
        R.sfx(start + 0.9, "pop3", 0.7, 0.0)
        R.sfx(start + 1.0, "pebble_logo", 1.0, -0.3)
        R.sfx(start + 1.15, "whoosh", 0.5, 0.4)
        R.sfx(start + 1.4, "msto_logo", 1.0, 0.4)
        R.sfx(start + INTRO_LEN - 0.5, "whoosh_out", 0.6, 0.0)


def checkpoint(done, stage_name, col):
    def fn(cr, t, start, register):
        background(cr, start + t)
        k = R.popk(t, 0.05, 0.4) * (1 - (R.in_back((t - CHECK_LEN + 0.4) / 0.4) if t > CHECK_LEN - 0.4 else 0))
        R.text(cr, "GREAT JOB!", 960, 300, 150, R.hexc("#FF4D6D"), outline=R.WHITE, ow=22, scale=k, rot=-0.03)
        R.text(cr, "%d puzzles done. Next: %s!" % (done, stage_name), 960, 450, 60, R.NAVY, scale=R.popk(t, 0.4))
        for i, xs in enumerate((760, 960, 1160)):
            ks = R.popk(t, 0.5 + 0.2 * i, 0.4)
            if ks > 0:
                cr.save(); cr.translate(xs, 610 - (25 if i == 1 else 0)); cr.scale(ks, ks); cr.rotate(0.15 * math.sin(start + t + i))
                items.draw("star", cr, 200 if i == 1 else 160); cr.restore()
        b = abs(math.sin(t * 5.0)) * 40
        R.pebble2(cr, 560, 900 - b, 1.2, start + t, "cheer", (0, -0.4), "up")
        msto(cr, 1380, 820, 0.33, "happy", start + t, abs(math.sin(t * 5.0 + 1.2)) * 30)
        R.confetti(cr, t, 0.1, 960, 300, n=70, seed=done, spread=1100)
        if register:
            R.sfx(start + 0.05, "ding2", 0.9, 0.0); R.sfx(start + 0.1, "sparkle2", 0.7, 0.0)
            R.sfx(start + 0.3, "pebble_yay", 0.9, -0.3)
            R.sfx(start + 0.55, "msto_yay", 0.9, 0.4)
            for i in range(3):
                R.sfx(start + 0.5 + 0.2 * i, "pop%d" % (3 + i), 0.8, (i - 1) * 0.5)
    return ("check%02d" % done, CHECK_LEN, fn)


def outro(cr, t, start, register):
    background(cr, start + t)
    k = R.popk(t, 0.05, 0.4)
    R.text(cr, "YOU DID IT!", 960, 260, 160, R.hexc("#FF4D6D"), outline=R.WHITE, ow=24, scale=k, rot=-0.03)
    R.text(cr, "%d puzzles. Super eyes, super counting!" % len(LEVELS), 960, 410, 58, R.NAVY, scale=R.popk(t, 0.5))
    R.text(cr, "New Puzzle Marathon every Saturday", 960, 520, 50, R.hexc("#5A6B7B"), scale=R.popk(t, 2.4))
    b = abs(math.sin(t * 4.0)) * 40 if t > 0.8 else 0
    R.pebble2(cr, 640, 900 - b, 1.3, start + t, "cheer" if t > 0.8 else "idle", (0.3, -0.4), "up" if t > 0.8 else "wave", wave=t * 9)
    msto(cr, 1290, 820, 0.36, "happy", start + t, abs(math.sin(t * 4.0 + 1.0)) * 30 if t > 0.8 else 0)
    R.confetti(cr, t, 0.8, 960, 260, n=90, seed=7, spread=1200)
    if register:
        R.sfx(start + 0.05, "pop_big", 0.7, 0.0)
        R.sfx(start + 0.8, "ding2", 0.9, 0.0); R.sfx(start + 0.85, "sparkle2", 0.7, 0.0)
        R.sfx(start + 0.9, "pebble_giggle", 0.9, -0.3)
        R.sfx(start + 1.3, "msto_giggle", 0.9, 0.4)
        R.sfx(start + 1.9, "msto_yay", 0.8, 0.4)
        R.sfx(start + 2.4, "pop3", 0.6, 0.0)
        R.sfx(start + 3.4, "pebble_logo", 0.9, -0.3)
        R.sfx(start + 3.75, "msto_logo", 0.9, 0.3)


def build_scenes():
    R.DRAW_BG = False
    R.SLIDE = 2000
    scenes = [("intro", INTRO_LEN, intro)]
    done = 0
    for si, (diff, col, cnt) in enumerate(STAGES):
        for j in range(cnt):
            scenes.append(level_scene(done)); done += 1
        if si < len(STAGES) - 1:
            scenes.append(checkpoint(done, STAGES[si + 1][0].lower(), STAGES[si + 1][1]))
    scenes.append(("outro", OUTRO_LEN, outro))
    return scenes


def register_all(scenes):
    return R.register_all(scenes)


def render_scene(name, dur, fn, start, outdir):
    nframes = int(round(dur * FPS))
    tmp = os.path.join(outdir, name + ".part.mp4"); final = os.path.join(outdir, name + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(nframes):
        cr = cairo.Context(surf)
        fn(cr, f / FPS, start, False)
        R.watermark(cr, W, H)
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
            cr = cairo.Context(surf); fn(cr, time_abs - start, start, False); R.watermark(cr, W, H)
            surf.write_to_png(path); return
        start += dur


# ---------------------------------------------------------------- YouTube text
TITLES = [
    "{c} Picture Puzzles for Kids! 🧩 Odd One Out & Counting Marathon #{n} | Puzzle Pebbles",
    "Puzzle Marathon #{n} 🧩 Find the Odd One & Count with Pebble and Msto | Kids Brain Games",
    "Can You Solve All {c}? 🧩 Kids Puzzle Marathon #{n}: Spot It & Count It | Puzzle Pebbles",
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
    c = len(LEVELS)
    title = TITLES[(n - 1) % len(TITLES)].format(c=c, n=n)
    e, m = STAGES[0][2], STAGES[0][2] + STAGES[1][2]
    chapters = ["0:00 Let's go!",
                "%s Easy puzzles" % _fmt(starts["level01"]),
                "%s Medium puzzles" % _fmt(starts["level%02d" % (e + 1)]),
                "%s Hard puzzles" % _fmt(starts["level%02d" % (m + 1)]),
                "%s You did it!" % _fmt(starts["outro"])]
    desc = [f"Puzzle Marathon #{n}: {c} picture puzzles in a row with Pebble and Msto the fox!",
            "Find the odd one out and count the pictures, from easy to hard.", "",
            "No reading and no talking: just look, count and have fun. Made for kids ages 4 to 8.",
            "Pause any time if your child needs more time.", ""] + chapters + [
            "", "New Puzzle Marathon every Saturday, and a new puzzle Short every day on Puzzle Pebbles.", "",
            "#puzzlesforkids #oddoneout #countingforkids #kidsgames #brainteasers"]
    tags = ["puzzles for kids", "kids puzzle marathon", "odd one out", "find the odd one out", "counting for kids",
            "how many", "brain games for kids", "visual puzzles", "preschool learning", "kindergarten games",
            "kids learning video", "puzzle pebbles", "pebble and msto"]
    return dict(series="marathon", episode=n, title=title[:100], description="\n".join(desc), tags=tags,
                seconds=round(total, 1), levels=c)
