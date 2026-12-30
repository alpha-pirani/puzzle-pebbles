"""Good Choices with Pebble and Msto: all the moments of "What Should Pebble Do?" in one 16:9 video of about 5 minutes."""
import math

import cairocffi as cairo

import choice as C
import marathon as M
import render as R
import stories as St
from art import THEMES_IQ as THEMES
from art import rich
from iq import bg

W, H = 1920, 1080
hexc, NAVY, WHITE = R.hexc, R.NAVY, R.WHITE
SETUP, THINK, SHOW = 2.4, 4.0, 3.6
K = 1.18
ORDER, NAMES = [], []


def setup(n):
    ORDER[:] = [k for t in zip(St.KIND, St.HABIT, St.THIRD) for k in t]
    C.EP.update(n=n, c=0); C.STORIES[:] = []
    for i, k in enumerate(ORDER):
        a = C.HAND.get(k) or C._setup_story(St.S[k])
        C.STORIES.append(a[:5] + ((i * 5 // 3 + n) % 2,) + a[5:])


def moment(i):
    scene, lesson, gasp = C.STORIES[i][0], C.STORIES[i][6], C.STORIES[i][7]
    tr = SETUP + THINK; dur = tr + SHOW

    def fn(cr, t, start, register):
        if register:
            R.sfx(start, "whoosh", .5, .3); R.sfx(start + .6, "pebble_hmm", .75, -.3)
            if gasp and i % 2 == 0:
                R.sfx(start + 1.0, "msto_gasp", .6, .3)
            R.sfx(start + SETUP - .5, "pop_big", .45, .3); R.sfx(start + SETUP - .3, "pop_big", .45, .3)
            for k in range(3):
                R.sfx(start + tr - 3 + k, "tick_hi" if k == 2 else "tick", .4)
            R.sfx(start + tr, "ding", .75); R.sfx(start + tr + .03, "sparkle", .45); R.sfx(start + tr + .8, "pebble_yay", .8, -.3)
            if i % 3 == 0:
                R.sfx(start + tr + 1.8, "msto_yay", .7, .3)
            return
        found = t >= tr; bg(cr, i)
        if found:
            rich(cr, [(lesson, "#FFE14D")], 960, 88, 125 * max(.05, R.popk(t, tr + .1, .35)), 1300, ow=.17)
        else:
            rich(cr, [("WHAT SHOULD ", "#FFFFFF"), ("PEBBLE DO?", "#FFE14D")], 960, 88, 118, 1330, ow=.17)
        cr.set_source_rgb(1, 1, 1); R.rrect(cr, 30, 38, 200, 94, 47); cr.fill(); R.text(cr, "%d/%d" % (i + 1, len(ORDER)), 130, 86, 52, NAVY)
        cr.save(); cr.translate(70 - C.SX * K, 225 - C.SY * K); cr.scale(K, K)
        cr.set_source_rgba(.05, .1, .25, .22); R.rrect(cr, C.SX - 12, C.SY + 4, C.SW + 24, C.SH + 24, 70); cr.fill()
        cr.set_source_rgb(1, 1, 1); R.rrect(cr, C.SX - 12, C.SY - 12, C.SW + 24, C.SH + 24, 70); cr.fill()
        R.rrect(cr, C.SX, C.SY, C.SW, C.SH, 58); cr.clip(); scene(cr, t, t - tr); cr.restore()
        for j in (0, 1):
            C.card(cr, i, j, 1500, 400 + j * 385, t, start, SETUP, tr, .92)
        if SETUP <= t < tr:
            p = R.clamp(1 - (t - SETUP) / THINK)
            cr.set_source_rgba(1, 1, 1, .5); R.rrect(cr, 330, 1000, 720, 46, 23); cr.fill()
            cr.set_source_rgb(*hexc("#22C55E" if p > .5 else "#FFC233" if p > .25 else "#FF4D6D")); R.rrect(cr, 330, 1000, max(46, 720 * p), 46, 23); cr.fill()
            cr.new_path(); cr.arc(300, 1023, 46, 0, 7); cr.set_source_rgb(*NAVY); cr.fill(); R.text(cr, str(max(1, math.ceil(p * THINK))), 300, 1024, 60, WHITE)
        if found:
            R.confetti(cr, t, tr, 1500, 400 + C.STORIES[i][5] * 385, n=46, seed=i, spread=800)
    return ("m%02d" % (i + 1), dur, fn)


def intro(cr, t, start, register):
    if register:
        R.sfx(start, "whoosh", .6); R.sfx(start + .2, "pebble_logo", .85); R.sfx(start + 1.5, "msto_logo", .8); R.sfx(start + .1, "pop_big", .5)
        return
    M.background(cr, start + t)
    rich(cr, [("GOOD ", "#FFFFFF"), ("CHOICES", "#FFE14D")], 960, 250, 225, ow=.18)
    rich(cr, [("WITH PEBBLE & MSTO", "#FFFFFF")], 960, 455, 110 * max(.05, R.popk(t, .25)), ow=.2)
    R.pebble2(cr, 640, 800 - 35 * abs(math.sin(t * 5)) * (t < 1.3), 2.1, start + t, "cheer", (.3, 0), "wave", 0.0, wave=t * 7)
    M.msto(cr, 1270, 835, .60, "happy", start + t)


def outro(cr, t, start, register):
    if register:
        R.sfx(start, "whoosh", .5); R.sfx(start + .3, "sparkle2", .6); R.sfx(start + .4, "pebble_yay", .85); R.sfx(start + 1.6, "msto_yay", .8)
        return
    M.background(cr, start + t)
    rich(cr, [("YOU ARE ", "#FFFFFF"), ("KIND!", "#FFE14D")], 960, 240, 250, ow=.18)
    R.text(cr, "Which good choice will you make today?", 960, 450, 84, NAVY, scale=max(.01, R.popk(t, .3)))
    R.pebble2(cr, 640, 800, 2.0, start + t, "cheer", (.3, 0), "up", 0.0); M.msto(cr, 1270, 845, .58, "happy", start + t)
    C.hearts(cr, t % 2.6, .3, 960, 760); R.confetti(cr, t, .3, 960, 500, n=90, seed=9, spread=1400)


def build_scenes():
    return [("intro", 3.2, intro)] + [moment(i) for i in range(len(ORDER))] + [("outro", 5.0, outro)]


register_all, render_scene = R.register_all, M.render_scene


def still(time_abs, path):
    start = 0.0
    for _, dur, fn in build_scenes():
        if time_abs < start + dur:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
            fn(cr, time_abs - start, start, False); R.watermark(cr, W, H); s.write_to_png(path); return
        start += dur


def metadata(n):
    setup(n)
    t, ch = 0.0, ["0:00 Hello from Pebble and Msto!"]
    for i, (nm, d, _) in enumerate(build_scenes()):
        if 1 <= i <= len(ORDER) and (i - 1) % 3 == 0:
            ch.append(M._fmt(t + .9) + " " + St.WORDS[ORDER[i - 1]][0])
        t += d
    desc = ["What should Pebble do? %d little moments about sharing, helping, saying sorry, washing hands, staying safe and more!" % len(ORDER), "",
            "Look at the two pictures, pick the good choice, then see what happens. Pebble and Msto the fox help kids practise kindness, good habits and safety.",
            "No talking and no music, just playful sounds. Made for kids ages 3 to 8.", ""] + ch + [
            "", "For grown-ups: pause and ask, \"What would you do?\"", "", "#goodhabits #kindnessforkids #socialskills #kidslearning #preschool"]
    tags = ["good habits for kids", "kindness for kids", "good choices for kids", "manners for kids", "which one is right", "social skills for kids", "what should pebble do",
            "good behavior for kids", "safety for kids", "preschool learning", "kindergarten learning", "educational videos for kids", "puzzle pebbles"]
    title = "Good Choices for Kids! 💛 %d Moments About Sharing, Manners & Good Habits | Puzzle Pebbles" % len(ORDER)
    return dict(series="choice-long", episode=n, title=title[:100], description="\n".join(desc), tags=tags, seconds=round(t, 1), levels=list(ORDER))
