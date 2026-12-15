"""Pebble v2 — the Puzzle Pebbles brand mascot. Drawn with cairo, origin at body centre.

moods: 'idle', 'search', 'surprise', 'cheer'
arms:  'side', 'wave', 'up', 'none' (none = hands drawn separately, e.g. gripping a card edge)
lens:  0..1 how far the magnifying glass is raised (search pose)
"""
import math
import cairocffi as cairo

NAVY = (0.106, 0.149, 0.2)


def hexc(h, a=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)


def _ell(cr, cx, cy, rx, ry, rot=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(max(rx, 0.01), max(ry, 0.01))
    cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()


def _body_path(cr):
    cr.move_to(-90, 22)
    cr.curve_to(-93, -52, -52, -80, 0, -80)
    cr.curve_to(52, -80, 93, -52, 90, 22)
    cr.curve_to(88, 64, 50, 77, 0, 77)
    cr.curve_to(-50, 77, -88, 64, -90, 22)
    cr.close_path()


def _sprout(cr, t):
    sway = 0.10 * math.sin(t * 2.6)
    cr.save(); cr.translate(0, -78); cr.rotate(sway)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(*hexc("#2A9A47")); cr.set_line_width(7)
    cr.move_to(0, 2); cr.curve_to(2, -10, -2, -18, 0, -26); cr.stroke()
    for side, ang, size in ((-1, 0.55, 1.0), (1, 0.75, 1.12)):
        cr.save(); cr.translate(0, -24); cr.rotate(side * ang); cr.scale(side * size, size)
        cr.move_to(0, 0); cr.curve_to(8, -22, 36, -24, 44, -6); cr.curve_to(34, 10, 10, 10, 0, 0); cr.close_path()
        g = cairo.LinearGradient(0, -20, 40, 6)
        g.add_color_stop_rgb(0, *hexc("#8BEA7E")); g.add_color_stop_rgb(1, *hexc("#3DBB55"))
        cr.set_source(g); cr.fill_preserve()
        cr.set_source_rgb(*hexc("#2A9A47")); cr.set_line_width(3.5); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.55); cr.set_line_width(2.5)
        cr.move_to(6, -2); cr.curve_to(16, -8, 26, -9, 36, -6); cr.stroke()
        cr.restore()
    cr.restore()


def _eye(cr, ex, ey, mood, look, blink, scale=1.0):
    lx, ly = look
    cr.save(); cr.translate(ex + lx * 6, ey + ly * 5); cr.scale(scale, scale)
    if mood == "cheer":  # happy closed arcs ^ ^
        cr.set_source_rgb(*NAVY); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.arc(0, 6, 13, math.pi * 1.15, math.pi * 1.85); cr.stroke()
        cr.restore(); return
    if blink < 0.3:
        cr.set_source_rgb(*NAVY); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.arc(0, -2, 12, math.pi * 0.15, math.pi * 0.85); cr.stroke()
        cr.restore(); return
    rx, ry = (15, 19) if mood != "surprise" else (16, 21)
    _ell(cr, 0, 0, rx, ry * blink); cr.set_source_rgb(*NAVY); cr.fill()
    # iris sheen
    g = cairo.LinearGradient(0, -ry, 0, ry)
    g.add_color_stop_rgba(0, 0.25, 0.45, 0.65, 0.0); g.add_color_stop_rgba(1, 0.3, 0.55, 0.8, 0.55)
    _ell(cr, 0, 2, rx * 0.8, ry * 0.75 * blink); cr.set_source(g); cr.fill()
    cr.set_source_rgb(1, 1, 1)
    _ell(cr, 5, -7 * blink, 6, 6 * blink); cr.fill()
    _ell(cr, -5, 7 * blink, 3, 3 * blink); cr.fill()
    cr.restore()


def _brows(cr, mood, t):
    cr.set_source_rgb(*NAVY); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == "search":
        cr.move_to(-44, -46); cr.line_to(-22, -42); cr.stroke()
        cr.arc(32, -38, 14, math.pi * 1.2, math.pi * 1.8); cr.stroke()
    elif mood == "surprise":
        for bx in (-32, 32):
            cr.arc(bx, -42, 13, math.pi * 1.2, math.pi * 1.8); cr.stroke()
    elif mood == "cheer":
        for bx in (-32, 32):
            cr.arc(bx, -34, 12, math.pi * 1.25, math.pi * 1.75); cr.stroke()
    else:
        for bx in (-32, 32):
            cr.arc(bx, -36, 12, math.pi * 1.3, math.pi * 1.7); cr.stroke()


def _mouth(cr, mood):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if mood == "idle":
        cr.set_source_rgb(*NAVY); cr.set_line_width(4.5)
        cr.arc(-7, 16, 7, 0.1 * math.pi, 0.9 * math.pi); cr.stroke()
        cr.arc(7, 16, 7, 0.1 * math.pi, 0.9 * math.pi); cr.stroke()
    elif mood == "search":
        cr.set_source_rgb(*NAVY); cr.set_line_width(4.5)
        cr.move_to(-9, 20); cr.curve_to(-3, 25, 5, 25, 11, 18); cr.stroke()
    elif mood == "surprise":
        _ell(cr, 0, 24, 9, 11); cr.set_source_rgb(*hexc("#6E1B39")); cr.fill_preserve()
        cr.set_source_rgb(*NAVY); cr.set_line_width(4); cr.stroke()
    else:  # cheer
        cr.move_to(-26, 14); cr.curve_to(-22, 50, 22, 50, 26, 14); cr.close_path()
        cr.set_source_rgb(*hexc("#6E1B39")); cr.fill_preserve()
        cr.set_source_rgb(*NAVY); cr.set_line_width(4.5); cr.stroke()
        cr.save(); cr.move_to(-26, 14); cr.curve_to(-22, 50, 22, 50, 26, 14); cr.close_path(); cr.clip()
        _ell(cr, 2, 40, 14, 9); cr.set_source_rgb(*hexc("#FF7FA3")); cr.fill(); cr.restore()
        cr.set_source_rgb(1, 1, 1); cr.rectangle(-14, 15, 28, 6); cr.fill()


def _arm(cr, x, y, rot):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    _ell(cr, 0, 0, 13, 22); cr.set_source_rgb(*hexc("#2FB8A6")); cr.fill_preserve()
    cr.set_source_rgb(*hexc("#137A6F")); cr.set_line_width(4.5); cr.stroke()
    cr.restore()


def hand(cr, x, y, s=1.0):
    """A small mitten hand, used for gripping a card edge."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    _ell(cr, 0, 0, 17, 13); cr.set_source_rgb(*hexc("#45CDBB")); cr.fill_preserve()
    cr.set_source_rgb(*hexc("#137A6F")); cr.set_line_width(4.5); cr.stroke()
    cr.set_line_width(3)
    for fx in (-5, 5):
        cr.move_to(fx, 6); cr.line_to(fx, 12); cr.stroke()
    cr.restore()


def magnifier(cr, cx, cy, r, hx, hy):
    """Lens ring at (cx,cy) radius r, handle to (hx,hy)."""
    a = math.atan2(hy - cy, hx - cx)
    sx, sy = cx + math.cos(a) * (r + 4), cy + math.sin(a) * (r + 4)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(*hexc("#7A4A2B")); cr.set_line_width(r * 0.36)
    cr.move_to(sx, sy); cr.line_to(hx, hy); cr.stroke()
    cr.set_source_rgba(0.75, 0.9, 1.0, 0.22); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(r * 0.12)
    cr.arc(cx, cy, r * 0.7, math.pi * 1.1, math.pi * 1.45); cr.stroke()
    cr.set_source_rgb(*hexc("#FFB21F")); cr.set_line_width(r * 0.22); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgb(*hexc("#D98A00")); cr.set_line_width(r * 0.06); cr.arc(cx, cy, r + r * 0.11, 0, 2 * math.pi); cr.stroke()


def pebble(cr, x, y, s=1.0, t=0.0, mood="idle", look=(0, 0), arms="side", lens=0.0, squash=0.0, wave=0.0):
    cr.save(); cr.translate(x, y)
    cr.scale(s * (1 + squash * 0.12), s * (1 - squash * 0.12))
    # arms behind body
    if arms == "side":
        _arm(cr, -88, 30, 0.5); _arm(cr, 88, 30, -0.5)
    elif arms == "up":
        _arm(cr, -104, -14, -0.95); _arm(cr, 104, -14, 0.95)
    elif arms == "wave":
        _arm(cr, -88, 30, 0.5); _arm(cr, 86, -30 + 8 * math.sin(wave), 0.6 + 0.35 * math.sin(wave))
    # feet
    cr.set_source_rgb(*hexc("#1E9C8C"))
    for fx in (-40, 40):
        _ell(cr, fx, 74, 24, 13); cr.fill()
    # body
    _body_path(cr)
    g = cairo.RadialGradient(-28, -42, 8, 0, 0, 115)
    g.add_color_stop_rgb(0, *hexc("#9AF2E5")); g.add_color_stop_rgb(0.5, *hexc("#4ACFBE")); g.add_color_stop_rgb(1, *hexc("#1FA393"))
    cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgb(*hexc("#137A6F")); cr.set_line_width(5); cr.stroke()
    # belly + shine
    cr.set_source_rgba(*hexc("#E3FFFA"), 0.6); _ell(cr, 0, 44, 46, 24); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.6); _ell(cr, -46, -46, 19, 10, -0.6); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.8); _ell(cr, -20, -62, 4.5, 4.5); cr.fill()
    _sprout(cr, t)
    # face
    ph = t % 3.9
    blink = 0.1 if ph < 0.12 else 1.0
    _brows(cr, mood, t)
    for ex in (-32, 32):
        _eye(cr, ex, -14, mood, look, blink)
    for cx in (-58, 58):
        cg = cairo.RadialGradient(cx, 16, 2, cx, 16, 17)
        cg.add_color_stop_rgba(0, *hexc("#FF6F9F"), 0.95); cg.add_color_stop_rgba(0.6, *hexc("#FF7FA8"), 0.75); cg.add_color_stop_rgba(1, *hexc("#FF8FB3"), 0.0)
        cr.set_source(cg); _ell(cr, cx, 16, 18, 12); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.7)
    for cx in (-62, 54):
        _ell(cr, cx, 13, 3, 2); cr.fill()
    _mouth(cr, mood)
    # magnifying glass in front of the left eye
    if lens > 0.01:
        k = lens
        cx, cy = -32 + look[0] * 6, -14 + look[1] * 5
        lx_, ly_ = cx + (1 - k) * -40, cy + (1 - k) * 90
        # magnified eye inside the lens
        cr.save(); cr.arc(lx_, ly_, 33, 0, 2 * math.pi); cr.clip()
        _body_path(cr); cr.set_source_rgb(*hexc("#7FE6D8")); cr.fill()
        _eye(cr, -32, -14, mood, look, blink, scale=1.45)
        cr.restore()
        magnifier(cr, lx_, ly_, 33, lx_ - 34, ly_ + 78)
    cr.restore()
