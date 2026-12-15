"""Dot (ladybug) and Rolo (snail): Pebble's friends, same soft 3D style. Origin near body centre."""
import math, random
import cairocffi as cairo
from pebble3 import _ell, _eye, hexc, LASH

def _radial(cr, cx, cy, r, stops, hx=-0.35, hy=-0.5):
    g = cairo.RadialGradient(cx + hx * r, cy + hy * r, r * 0.05, cx + hx * r * 0.3, cy + hy * r * 0.3, r * 1.1)
    for o, c in stops:
        g.add_color_stop_rgb(o, *hexc(c))
    return g

def _shine(cr, cx, cy, rx, ry, rot=-0.5, a=0.75):
    g = cairo.RadialGradient(cx, cy, 0.5, cx, cy, max(rx, ry))
    g.add_color_stop_rgba(0, 1, 1, 1, a); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(g); _ell(cr, cx, cy, rx, ry, rot); cr.fill()

def _shadow(cr, y, rx):
    g = cairo.RadialGradient(0, 0, 1, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.05, 0.15, 0.2, 0.3); g.add_color_stop_rgba(1, 0.05, 0.15, 0.2, 0)
    cr.save(); cr.translate(0, y); cr.scale(rx, rx * 0.17); cr.set_source(g); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()

def _mouth(cr, x, y, mood, col=LASH, w=1.0):
    cr.save(); cr.translate(x, y); cr.scale(w, w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*col); cr.set_line_width(3.4)
    if mood == "happy":
        cr.new_path(); cr.move_to(-11, -2); cr.curve_to(-4, 9, 4, 9, 11, -2); cr.stroke()
    elif mood == "laugh":
        cr.new_path(); cr.move_to(-14, -3); cr.curve_to(-8, -1, 8, -1, 14, -3); cr.curve_to(10, 18, -10, 18, -14, -3); cr.close_path()
        cr.set_source_rgb(*hexc("#5A1020")); cr.fill_preserve(); cr.set_source_rgb(*col); cr.set_line_width(2.6); cr.stroke()
        cr.set_source_rgb(*hexc("#FF8FA8")); _ell(cr, 1, 10, 6, 3.5); cr.fill()
    elif mood == "surprise":
        _ell(cr, 0, 4, 6, 8); cr.set_source_rgb(*hexc("#4A0E1C")); cr.fill_preserve(); cr.set_source_rgb(*col); cr.set_line_width(2.4); cr.stroke()
    else:  # sleepy / calm
        cr.new_path(); cr.move_to(-8, 2); cr.curve_to(-3, 5, 3, 5, 8, 2); cr.stroke()
    cr.restore()

# ---------------- Dot the ladybug ----------------
SPOTS = [(-28, -2, 11), (26, -4, 10), (-34, 26, 9), (33, 24, 9.5), (-14, 44, 7.5), (15, 44, 8)]

def dot(cr, x, y, s=1.0, t=0.0, mood="happy", look=(0, 0), shadow=True, flap=0.0):
    cr.save(); cr.translate(x, y)
    if shadow: _shadow(cr, 66 * s, 62 * s)
    cr.scale(s, s)
    # legs
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(*hexc("#2C2F3D")); cr.set_line_width(6)
    for lx, ly, ex in ((-30, 50, -44), (-10, 56, -16), (10, 56, 16), (30, 50, 44)):
        cr.new_path(); cr.move_to(lx, ly); cr.line_to(ex, 64); cr.stroke()
    # little wings peeking (flap)
    if flap > 0:
        for side in (-1, 1):
            cr.save(); cr.translate(side * 40, 0); cr.rotate(side * (0.4 + 0.5 * flap))
            cr.set_source_rgba(0.85, 0.95, 1, 0.55); _ell(cr, side * 22, -8, 30, 16); cr.fill(); cr.restore()
    # shell
    cr.set_source(_radial(cr, 0, 16, 60, [(0, "#FF8A7A"), (0.45, "#E7322E"), (1, "#8C1212")])); _ell(cr, 0, 16, 58, 48); cr.fill()
    cr.save(); _ell(cr, 0, 16, 58, 48); cr.clip()
    for sx, sy, sr in SPOTS:
        g = cairo.RadialGradient(sx - sr * 0.3, sy - sr * 0.3, 0.5, sx, sy, sr)
        g.add_color_stop_rgb(0, *hexc("#3A3F52")); g.add_color_stop_rgb(1, *hexc("#15171F"))
        cr.set_source(g); _ell(cr, sx, sy, sr, sr * 0.92); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.35); _ell(cr, sx - sr * 0.35, sy - sr * 0.4, sr * 0.28, sr * 0.18, -0.4); cr.fill()
    ao = cairo.LinearGradient(0, 20, 0, 66); ao.add_color_stop_rgba(0, 0.3, 0, 0, 0); ao.add_color_stop_rgba(1, 0.3, 0, 0, 0.45)
    cr.set_source(ao); cr.paint()
    cr.set_source_rgba(0.25, 0.02, 0.02, 0.55); cr.set_line_width(3); cr.new_path(); cr.move_to(0, -12); cr.line_to(0, 66); cr.stroke()
    _shine(cr, -26, -8, 20, 10, -0.5, 0.7); _shine(cr, 30, 2, 8, 4, -0.6, 0.45)
    cr.restore()
    # head
    hx, hy = 0, -30
    sway = 0.12 * math.sin(t * 3)
    for side in (-1, 1):
        cr.save(); cr.translate(hx + side * 12, hy - 26); cr.rotate(side * 0.35 + sway)
        cr.set_source_rgb(*hexc("#2C2F3D")); cr.set_line_width(4); cr.new_path(); cr.move_to(0, 0); cr.curve_to(side * 4, -14, side * 10, -22, side * 8, -32); cr.stroke()
        cr.set_source(_radial(cr, side * 8, -34, 8, [(0, "#FF9A8A"), (1, "#C21F1F")])); cr.new_path(); cr.arc(side * 8, -34, 7, 0, 2 * math.pi); cr.fill()
        cr.restore()
    cr.set_source(_radial(cr, hx, hy, 40, [(0, "#6A7090"), (0.5, "#3A3F55"), (1, "#1E2130")])); _ell(cr, hx, hy, 40, 34); cr.fill()
    _shine(cr, hx - 16, hy - 18, 12, 6, -0.4, 0.5)
    for cx_ in (-26, 26):
        g = cairo.RadialGradient(hx + cx_, hy + 12, 1, hx + cx_, hy + 12, 10)
        g.add_color_stop_rgba(0, 1, 0.45, 0.6, 0.85); g.add_color_stop_rgba(1, 1, 0.45, 0.6, 0)
        cr.set_source(g); _ell(cr, hx + cx_, hy + 12, 10, 7); cr.fill()
    lid = {"happy": 0.0, "laugh": 0.0, "surprise": -0.06, "sleepy": 0.45}.get(mood, 0.0)
    if (t % 3.3) < 0.12: lid = 1.0
    em = "cheer" if mood == "laugh" else ("surprise" if mood == "surprise" else "idle")
    for ex in (-14, 14):
        _eye(cr, hx + ex, hy - 4, look, lid, em, scale=0.62, lid_cols=("#4A5070", "#2C3045"), iris=("#0E1A2A", "#1E4C7A", "#4C9BD6", "#12304F"))
    _mouth(cr, hx, hy + 18, mood, col=hexc("#FFB3C2"), w=0.8)
    cr.restore()

# ---------------- Rolo the snail ----------------
def _shell_spiral(cr, cx, cy, r):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(0.45, 0.2, 0.04, 0.55); cr.set_line_width(r * 0.09)
    cr.new_path()
    for i in range(0, 260):
        a = i * 0.05
        rr = r * 0.88 * (1 - i / 280)
        px, py = cx + math.cos(a) * rr * 0.98, cy + math.sin(a) * rr
        (cr.move_to if i == 0 else cr.line_to)(px, py)
    cr.stroke()

def rolo(cr, x, y, s=1.0, t=0.0, mood="sleepy", look=(0, 0), shadow=True):
    cr.save(); cr.translate(x, y)
    if shadow: _shadow(cr, 74 * s, 110 * s)
    cr.scale(s, s)
    body = [(0, "#E6DBFF"), (0.45, "#B39DEB"), (1, "#6E56B8")]
    # foot (long body)
    fg = cairo.LinearGradient(0, 34, 0, 82)
    fg.add_color_stop_rgb(0, *hexc("#D9CCFF")); fg.add_color_stop_rgb(0.5, *hexc("#A48BE3")); fg.add_color_stop_rgb(1, *hexc("#5E47A6"))
    cr.set_source(fg); cr.new_path(); cr.move_to(-104, 60); cr.curve_to(-104, 36, -40, 40, 40, 44); cr.curve_to(90, 46, 118, 58, 112, 70)
    cr.curve_to(104, 80, 40, 80, -40, 80); cr.curve_to(-90, 80, -104, 74, -104, 60); cr.close_path(); cr.fill()
    _shine(cr, 30, 50, 40, 4, 0.02, 0.45)
    # eye stalks behind head top
    bob = 3 * math.sin(t * 1.4)
    stalks = [(-88, -16, -100, -64 + bob), (-58, -18, -50, -66 - bob)]
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx, sy, ex, ey in stalks:
        g = cairo.LinearGradient(sx - 6, 0, sx + 6, 0)
        g.add_color_stop_rgb(0, *hexc("#7C64C4")); g.add_color_stop_rgb(0.5, *hexc("#C9B8F5")); g.add_color_stop_rgb(1, *hexc("#7C64C4"))
        cr.set_source(g); cr.set_line_width(11); cr.new_path(); cr.move_to(sx, sy); cr.curve_to(sx - 2, sy - 20, ex + 2, ey + 18, ex, ey); cr.stroke()
    # shell
    cx, cy, r = 30, 0, 58
    cr.set_source(_radial(cr, cx, cy, r, [(0, "#FFE0A8"), (0.45, "#E39A45"), (1, "#7A3E10")])); cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.fill()
    cr.save(); cr.new_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.clip()
    _shell_spiral(cr, cx + 4, cy + 2, r)
    ao = cairo.LinearGradient(0, 10, 0, 60); ao.add_color_stop_rgba(0, 0.25, 0.1, 0, 0); ao.add_color_stop_rgba(1, 0.25, 0.1, 0, 0.45)
    cr.set_source(ao); cr.paint()
    _shine(cr, cx - 26, cy - 30, 22, 11, -0.6, 0.65)
    cr.restore()
    # head / neck
    cr.set_source(_radial(cr, -72, 18, 46, body)); _ell(cr, -72, 18, 32, 44); cr.fill()
    _shine(cr, -84, -6, 8, 14, -0.2, 0.5)
    for cx_ in (-92, -52):
        g = cairo.RadialGradient(cx_, 30, 1, cx_, 30, 10)
        g.add_color_stop_rgba(0, 1, 0.5, 0.65, 0.8); g.add_color_stop_rgba(1, 1, 0.5, 0.65, 0)
        cr.set_source(g); _ell(cr, cx_, 30, 10, 7); cr.fill()
    _mouth(cr, -72, 36, mood, col=hexc("#4A2E8A"), w=0.9)
    # eyes on the stalk tips
    lid = {"happy": 0.18, "laugh": 0.0, "surprise": -0.06, "sleepy": 0.5}.get(mood, 0.3)
    if (t % 4.7) < 0.14: lid = 1.0
    em = "cheer" if mood == "laugh" else ("surprise" if mood == "surprise" else "idle")
    for _, _, ex, ey in stalks:
        _eye(cr, ex, ey, look, lid, em, scale=0.74, lid_cols=("#D9CCFF", "#9C86DD"), iris=("#13261A", "#2E6B3C", "#7BC46A", "#1B3F24"))
    cr.restore()
