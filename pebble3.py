"""Pebble v3 — the same Pebble, rendered closer to a soft 3D toy: no hard outline, key + rim light,
ambient occlusion, speckle texture, realistic eyes with iris, eyelids and catchlights.
Origin at body centre. moods: idle, search, surprise, cheer, sad, think."""
import math, random
import cairocffi as cairo

LASH = (0.05, 0.27, 0.25)


def hexc(h, a=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)


def _ell(cr, cx, cy, rx, ry, rot=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(max(rx, 0.01), max(ry, 0.01))
    cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()


def _body_path(cr):
    cr.new_path()
    cr.move_to(-90, 22)
    cr.curve_to(-93, -52, -52, -80, 0, -80)
    cr.curve_to(52, -80, 93, -52, 90, 22)
    cr.curve_to(88, 64, 50, 77, 0, 77)
    cr.curve_to(-50, 77, -88, 64, -90, 22)
    cr.close_path()


_r = random.Random(5)
SPECKS = [(_r.uniform(-85, 85), _r.uniform(-75, 72), _r.uniform(0.8, 2.2), _r.uniform(0.05, 0.13), _r.random() < 0.5) for _ in range(170)]


def _shade_blob(cr, path_fn, light=(-0.35, -0.55), base="#3CC6B4", hi="#B6F7EE", lo="#137F73", size=110):
    """Fill a closed path with key light, ambient occlusion and a rim light."""
    path_fn(cr)
    lx, ly = light[0] * size * 0.5, light[1] * size * 0.5
    g = cairo.RadialGradient(lx, ly, size * 0.05, lx * 0.3, ly * 0.3, size * 1.05)
    g.add_color_stop_rgb(0, *hexc(hi)); g.add_color_stop_rgb(0.45, *hexc(base)); g.add_color_stop_rgb(1, *hexc(lo))
    cr.set_source(g); cr.fill()


def _leaf(cr, side, ang, size, t):
    cr.save(); cr.translate(0, -24); cr.rotate(side * ang); cr.scale(side * size, size)
    cr.new_path(); cr.move_to(0, 0); cr.curve_to(8, -22, 36, -24, 44, -6); cr.curve_to(34, 10, 10, 10, 0, 0); cr.close_path()
    g = cairo.LinearGradient(4, -22, 30, 10)
    g.add_color_stop_rgb(0, *hexc("#B4F59A")); g.add_color_stop_rgb(0.5, *hexc("#5ACB55")); g.add_color_stop_rgb(1, *hexc("#2E8F3A"))
    cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgba(0.1, 0.4, 0.15, 0.55); cr.set_line_width(1.6); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(0.85, 1, 0.8, 0.75); cr.set_line_width(2.2)
    cr.move_to(5, -1); cr.curve_to(15, -8, 27, -9, 38, -6); cr.stroke()
    cr.set_source_rgba(0.85, 1, 0.8, 0.4); cr.set_line_width(1.2)
    for vx in (14, 22, 30):
        cr.move_to(vx, -7); cr.line_to(vx + 4, -14); cr.stroke()
        cr.move_to(vx, -6); cr.line_to(vx + 5, 1); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.45); _ell(cr, 20, -12, 7, 2.5, -0.25); cr.fill()
    cr.restore()


def _sprout(cr, t):
    sway = 0.09 * math.sin(t * 2.6)
    cr.save(); cr.translate(0, -76); cr.rotate(sway)
    g = cairo.LinearGradient(-4, 0, 4, 0)
    g.add_color_stop_rgb(0, *hexc("#2E8F3A")); g.add_color_stop_rgb(0.5, *hexc("#6BD56A")); g.add_color_stop_rgb(1, *hexc("#2E8F3A"))
    cr.set_source(g); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_path(); cr.move_to(0, 4); cr.curve_to(2, -8, -2, -16, 0, -26); cr.stroke()
    _leaf(cr, -1, 0.55, 1.0, t); _leaf(cr, 1, 0.75, 1.12, t)
    cr.restore()


def _eye(cr, ex, ey, look, lid, mood, scale=1.0, right=False, lid_cols=("#7FE3D5", "#3DBFAE"), iris=("#2A1608", "#7A4A1F", "#C88A3C", "#5A3412")):
    """lid: 0 = wide open, 1 = closed. Realistic eye with iris and lids."""
    cr.save(); cr.translate(ex, ey); cr.scale(scale, scale)
    rx, ry = 17.5, 21.5
    if mood == "cheer":  # happy closed eyes
        cr.set_source_rgb(*LASH); cr.set_line_width(4.2); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.new_path(); cr.arc(0, 10, 15, math.pi * 1.16, math.pi * 1.84); cr.stroke()
        cr.restore(); return
    # socket shading
    sg = cairo.RadialGradient(0, 2, ry * 0.8, 0, 2, ry * 1.45)
    sg.add_color_stop_rgba(0, 0.03, 0.35, 0.31, 0.18); sg.add_color_stop_rgba(1, 0.03, 0.35, 0.31, 0.0)
    cr.set_source(sg); _ell(cr, 0, 2, rx * 1.45, ry * 1.4); cr.fill()
    # sclera
    cr.save(); _ell(cr, 0, 0, rx, ry); cr.clip()
    g = cairo.RadialGradient(-3, -4, 2, 0, 0, ry * 1.1)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.7, 0.95, 0.97, 0.99); g.add_color_stop_rgb(1, 0.78, 0.84, 0.9)
    cr.set_source(g); cr.paint()
    # iris
    lx, ly = look
    ir = 11.8 if mood != "surprise" else 9.6
    ix, iy = lx * 5.5, ly * 6 + 1.5
    ig = cairo.RadialGradient(ix, iy, 1, ix, iy, ir)
    ig.add_color_stop_rgb(0, *hexc(iris[0])); ig.add_color_stop_rgb(0.45, *hexc(iris[1])); ig.add_color_stop_rgb(0.8, *hexc(iris[2])); ig.add_color_stop_rgb(1, *hexc(iris[3]))
    cr.set_source(ig); cr.new_path(); cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 0.85, 0.55, 0.18); cr.set_line_width(0.8)
    for k in range(18):
        a = k * math.pi / 9
        cr.move_to(ix + math.cos(a) * ir * 0.45, iy + math.sin(a) * ir * 0.45)
        cr.line_to(ix + math.cos(a) * ir * 0.9, iy + math.sin(a) * ir * 0.9)
    cr.stroke()
    cr.set_source_rgba(0.15, 0.07, 0.02, 0.9); cr.set_line_width(1.4); cr.new_path(); cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.stroke()
    pr = 5.6 if mood != "surprise" else 4.0
    cr.set_source_rgb(0.03, 0.02, 0.03); cr.new_path(); cr.arc(ix, iy, pr, 0, 2 * math.pi); cr.fill()
    # lid shadow on the eyeball
    lg = cairo.LinearGradient(0, -ry, 0, -ry * 0.2)
    lg.add_color_stop_rgba(0, 0.05, 0.3, 0.28, 0.22); lg.add_color_stop_rgba(1, 0.05, 0.3, 0.28, 0.0)
    cr.set_source(lg); cr.paint()
    # catchlights
    cr.set_source_rgba(1, 1, 1, 0.95); _ell(cr, ix + 4.2, iy - 4.6, 3.6, 3.2); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.75); _ell(cr, ix - 3.8, iy + 4.2, 1.6, 1.6); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.22); cr.set_line_width(2.2)
    cr.new_path(); cr.arc(0, 0, ry * 0.78, math.pi * 1.1, math.pi * 1.35); cr.stroke()
    # upper eyelid (body coloured) coming down
    top = -ry - 2 + lid * (2 * ry + 2)
    cr.new_path(); cr.move_to(-rx - 4, -ry - 6); cr.line_to(rx + 4, -ry - 6); cr.line_to(rx + 4, top)
    cr.curve_to(rx * 0.4, top + 5, -rx * 0.4, top + 5, -rx - 4, top); cr.close_path()
    lgr = cairo.LinearGradient(0, -ry, 0, top + 4)
    lgr.add_color_stop_rgb(0, *hexc(lid_cols[0])); lgr.add_color_stop_rgb(1, *hexc(lid_cols[1]))
    cr.set_source(lgr); cr.fill()
    cr.restore()
    # lash line along the lid edge and soft outline
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if lid < 0.97:
        top = -ry - 2 + lid * (2 * ry + 2)
        cr.save(); _ell(cr, 0, 0, rx + 1.5, ry + 1.5); cr.clip()
        cr.set_source_rgb(*LASH); cr.set_line_width(3.4)
        cr.new_path(); cr.move_to(-rx - 4, top); cr.curve_to(-rx * 0.4, top + 5, rx * 0.4, top + 5, rx + 4, top); cr.stroke()
        cr.restore()
        cr.set_source_rgba(*LASH, 0.35); cr.set_line_width(1.4); _ell(cr, 0, 0, rx, ry); cr.stroke()
    else:
        cr.set_source_rgb(*LASH); cr.set_line_width(3.6)
        cr.new_path(); cr.arc(0, -2, 15, math.pi * 0.18, math.pi * 0.82); cr.stroke()
    cr.restore()


def _brows(cr, mood):
    col = (0.06, 0.38, 0.34, 0.85)
    shapes = {
        "idle": [(-32, -42, 0.10), (32, -42, -0.10)],
        "search": [(-32, -37, -0.30), (32, -46, -0.18)],
        "surprise": [(-32, -50, 0.15), (32, -50, -0.15)],
        "cheer": [(-32, -45, 0.18), (32, -45, -0.18)],
        "sad": [(-32, -42, -0.35), (32, -42, 0.35)],
        "think": [(-32, -44, 0.0), (32, -48, -0.3)],
    }
    for bx, by, rot in shapes.get(mood, shapes["idle"]):
        cr.save(); cr.translate(bx, by); cr.rotate(rot)
        cr.new_path(); cr.move_to(-12, 2); cr.curve_to(-6, -5, 6, -5, 12, 1); cr.curve_to(6, -1, -6, -1, -12, 2); cr.close_path()
        cr.set_source_rgba(*col); cr.fill_preserve(); cr.set_line_width(3); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
        cr.restore()


def _mouth(cr, mood):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if mood in ("idle", "think"):
        cr.set_source_rgb(*LASH); cr.set_line_width(3.6)
        cr.new_path(); cr.move_to(-12, 17); cr.curve_to(-5, 25, 5, 25, 12, 17); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(2)
        cr.new_path(); cr.move_to(-6, 27); cr.curve_to(-2, 29, 2, 29, 6, 27); cr.stroke()
    elif mood == "search":
        cr.set_source_rgb(*LASH); cr.set_line_width(3.6)
        cr.new_path(); cr.move_to(-8, 22); cr.curve_to(-2, 19, 5, 19, 10, 22); cr.stroke()
    elif mood == "sad":
        cr.set_source_rgb(*LASH); cr.set_line_width(3.6)
        cr.new_path(); cr.move_to(-11, 25); cr.curve_to(-4, 18, 4, 18, 11, 25); cr.stroke()
    elif mood == "surprise":
        _ell(cr, 0, 24, 9, 11.5)
        g = cairo.RadialGradient(0, 22, 1, 0, 24, 12)
        g.add_color_stop_rgb(0, *hexc("#2A0610")); g.add_color_stop_rgb(1, *hexc("#7A1E33"))
        cr.set_source(g); cr.fill()
        cr.set_source_rgba(1, 0.55, 0.65, 0.8); _ell(cr, 0, 31, 5, 3); cr.fill()
        cr.set_source_rgba(*LASH, 0.8); cr.set_line_width(2.4); _ell(cr, 0, 24, 9, 11.5); cr.stroke()
    else:  # cheer
        def lip():
            cr.new_path(); cr.move_to(-26, 13); cr.curve_to(-14, 18, 14, 18, 26, 13); cr.curve_to(22, 50, -22, 50, -26, 13); cr.close_path()
        lip()
        g = cairo.LinearGradient(0, 14, 0, 46)
        g.add_color_stop_rgb(0, *hexc("#3A0814")); g.add_color_stop_rgb(1, *hexc("#7E1F38"))
        cr.set_source(g); cr.fill()
        cr.save(); lip(); cr.clip()
        tg = cairo.RadialGradient(2, 44, 2, 2, 44, 16)
        tg.add_color_stop_rgb(0, *hexc("#FF9DB5")); tg.add_color_stop_rgb(1, *hexc("#D9506F"))
        cr.set_source(tg); _ell(cr, 2, 43, 15, 9); cr.fill()
        wg = cairo.LinearGradient(0, 15, 0, 22)
        wg.add_color_stop_rgb(0, 1, 1, 1); wg.add_color_stop_rgb(1, 0.85, 0.87, 0.9)
        cr.set_source(wg); cr.new_path(); cr.move_to(-18, 14); cr.curve_to(-8, 17, 8, 17, 18, 14); cr.line_to(16, 21)
        cr.curve_to(6, 23, -6, 23, -16, 21); cr.close_path(); cr.fill()
        cr.restore()
        cr.set_source_rgb(*LASH); cr.set_line_width(3); lip(); cr.stroke()


def _arm(cr, x, y, rot):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    def p(c):
        _ell(c, 0, 0, 13, 22)
    _shade_blob(cr, p, light=(-0.2, -0.7), size=28)
    cr.set_source_rgba(1, 1, 1, 0.35); _ell(cr, -4, -10, 4, 7); cr.fill()
    cr.restore()


def hand(cr, x, y, s=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    def p(c):
        _ell(c, 0, 0, 17, 13)
    _shade_blob(cr, p, light=(-0.3, -0.8), size=22)
    cr.set_source_rgba(*LASH, 0.45); cr.set_line_width(2)
    for fx in (-5, 5):
        cr.new_path(); cr.move_to(fx, 5); cr.line_to(fx, 11); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.4); _ell(cr, -5, -5, 5, 2.5); cr.fill()
    cr.restore()


def magnifier(cr, cx, cy, r, hx, hy):
    a = math.atan2(hy - cy, hx - cx)
    sx, sy = cx + math.cos(a) * (r + 3), cy + math.sin(a) * (r + 3)
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    hg = cairo.LinearGradient(sx - 6, sy, sx + 6, sy)
    hg.add_color_stop_rgb(0, *hexc("#5A3018")); hg.add_color_stop_rgb(0.5, *hexc("#A8673A")); hg.add_color_stop_rgb(1, *hexc("#5A3018"))
    cr.set_source(hg); cr.set_line_width(r * 0.38); cr.new_path(); cr.move_to(sx, sy); cr.line_to(hx, hy); cr.stroke()
    cr.set_source_rgba(0.8, 0.93, 1.0, 0.16); cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.75); cr.set_line_width(r * 0.1); cr.new_path(); cr.arc(cx, cy, r * 0.72, math.pi * 1.08, math.pi * 1.42); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(r * 0.06); cr.new_path(); cr.arc(cx, cy, r * 0.72, math.pi * 0.1, math.pi * 0.25); cr.stroke()
    rg = cairo.LinearGradient(cx - r, cy - r, cx + r, cy + r)
    rg.add_color_stop_rgb(0, *hexc("#FFF1B0")); rg.add_color_stop_rgb(0.35, *hexc("#F2B22A")); rg.add_color_stop_rgb(0.7, *hexc("#B87A00")); rg.add_color_stop_rgb(1, *hexc("#FFD970"))
    cr.set_source(rg); cr.set_line_width(r * 0.24); cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke()
    cr.restore()


def pebble(cr, x, y, s=1.0, t=0.0, mood="idle", look=(0, 0), arms="side", lens=0.0, squash=0.0, wave=0.0, shadow=True, lid=None):
    cr.save(); cr.translate(x, y)
    if shadow:
        sg = cairo.RadialGradient(0, 0, 1, 0, 0, 1)
        cr.save(); cr.translate(0, 84 * s); cr.scale(95 * s, 16 * s)
        sg.add_color_stop_rgba(0, 0.05, 0.15, 0.2, 0.32); sg.add_color_stop_rgba(1, 0.05, 0.15, 0.2, 0.0)
        cr.set_source(sg); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()
    cr.scale(s * (1 + squash * 0.12), s * (1 - squash * 0.12))
    if arms == "side":
        _arm(cr, -88, 30, 0.5); _arm(cr, 88, 30, -0.5)
    elif arms == "up":
        _arm(cr, -104, -14, -0.95); _arm(cr, 104, -14, 0.95)
    elif arms == "wave":
        _arm(cr, -88, 30, 0.5); _arm(cr, 86, -30 + 8 * math.sin(wave), 0.6 + 0.35 * math.sin(wave))
    # feet
    for fx in (-40, 40):
        cr.save(); cr.translate(fx, 73)
        _shade_blob(cr, lambda c: _ell(c, 0, 0, 24, 13), light=(-0.2, -0.9), base="#2BB3A2", hi="#7FE3D5", lo="#0F6E64", size=30)
        cr.restore()
    # body: key light
    _shade_blob(cr, _body_path, size=115)
    cr.save(); _body_path(cr); cr.clip()
    # ambient occlusion at the bottom
    ao = cairo.LinearGradient(0, 15, 0, 80)
    ao.add_color_stop_rgba(0, 0.0, 0.25, 0.22, 0.0); ao.add_color_stop_rgba(1, 0.0, 0.25, 0.22, 0.45)
    cr.set_source(ao); cr.paint()
    # belly
    bg = cairo.RadialGradient(0, 40, 4, 0, 44, 50)
    bg.add_color_stop_rgba(0, 0.9, 1, 0.97, 0.55); bg.add_color_stop_rgba(1, 0.9, 1, 0.97, 0.0)
    cr.set_source(bg); _ell(cr, 0, 44, 52, 30); cr.fill()
    # speckle texture
    for sx, sy, sr, sa, light in SPECKS:
        cr.set_source_rgba(1, 1, 1, sa * 0.7) if light else cr.set_source_rgba(0.0, 0.3, 0.27, sa)
        cr.new_path(); cr.arc(sx, sy, sr, 0, 2 * math.pi); cr.fill()
    # rim light along the right / lower edge
    rim = cairo.LinearGradient(-60, -60, 80, 60)
    rim.add_color_stop_rgba(0, 0.75, 1, 0.97, 0.0); rim.add_color_stop_rgba(0.65, 0.75, 1, 0.97, 0.0); rim.add_color_stop_rgba(1, 0.8, 1, 0.98, 0.75)
    cr.set_source(rim); cr.set_line_width(9); _body_path(cr); cr.stroke()
    # soft specular highlight
    hg = cairo.RadialGradient(-44, -50, 1, -44, -50, 30)
    hg.add_color_stop_rgba(0, 1, 1, 1, 0.8); hg.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    cr.set_source(hg); _ell(cr, -44, -50, 34, 22, -0.5); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.9); _ell(cr, -24, -64, 4, 2.6, -0.3); cr.fill()
    cr.restore()
    cr.set_source_rgba(0.02, 0.33, 0.3, 0.35); cr.set_line_width(1.6); _body_path(cr); cr.stroke()
    _sprout(cr, t)
    # face
    ph = t % 3.9
    blink = ph < 0.12
    base_lid = {"idle": 0.0, "search": 0.36, "surprise": -0.06, "cheer": 0.0, "sad": 0.22, "think": 0.12}.get(mood, 0.12)
    lid_v = 1.0 if blink else (base_lid if lid is None else lid)
    for cx in (-58, 58):
        cg = cairo.RadialGradient(cx, 18, 1, cx, 18, 17)
        cg.add_color_stop_rgba(0, *hexc("#FF5E8E"), 0.78); cg.add_color_stop_rgba(0.55, *hexc("#FF7AA2"), 0.42); cg.add_color_stop_rgba(1, *hexc("#FF8FB3"), 0.0)
        cr.set_source(cg); _ell(cr, cx, 18, 18, 12); cr.fill()
    _brows(cr, mood)
    for i, ex in enumerate((-32, 32)):
        _eye(cr, ex, -14, look, lid_v, mood, right=bool(i))
    _mouth(cr, mood)
    if lens > 0.01:
        k = lens
        lx_, ly_ = -32 + (1 - k) * -40, -14 + (1 - k) * 90
        cr.save(); cr.new_path(); cr.arc(lx_, ly_, 33, 0, 2 * math.pi); cr.clip()
        cr.set_source_rgb(*hexc("#6ED9CA")); cr.paint()
        _eye(cr, -32, -14, look, 1.0 if blink else 0.1, mood if mood != "search" else "idle", scale=1.45)
        cr.restore()
        magnifier(cr, lx_, ly_, 33, lx_ - 34, ly_ + 78)
    cr.restore()
