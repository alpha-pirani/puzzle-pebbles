"""Puzzle items for "Find the Odd One Out", drawn with cairo around (0, 0).

Each item has a normal look ("base") and odd looks sorted by how hard they are to spot.
Colour differences use clearly different hues (never red vs green), so colour-blind kids can play too.
"""
import math
import cairocffi as cairo

NAVY = (0.13, 0.19, 0.24)
TAU = 2 * math.pi


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def ell(cr, cx, cy, rx, ry):
    cr.new_sub_path()
    cr.save(); cr.translate(cx, cy); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, TAU); cr.restore()


def edge(cr, s, a=0.17):
    cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(max(2.0, 0.018 * s)); cr.stroke()


def fill_edge(cr, col, s, a=0.17):
    cr.set_source_rgb(*col); cr.fill_preserve(); edge(cr, s, a)


def shine(cr, x, y, rx, ry, a=0.5):
    cr.set_source_rgba(1, 1, 1, a); ell(cr, x, y, rx, ry); cr.fill()


def dot_eye(cr, x, y, r):
    cr.set_source_rgb(*NAVY); ell(cr, x, y, r, r * 1.15); cr.fill()
    cr.set_source_rgb(1, 1, 1); ell(cr, x + r * 0.35, y - r * 0.4, r * 0.35, r * 0.35); cr.fill()


def shut_eye(cr, x, y, r, w):
    cr.set_source_rgb(*NAVY); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_path(); cr.arc(x, y - r * 0.3, r, 0.15 * math.pi, 0.85 * math.pi); cr.stroke()


def smile(cr, x, y, r, w):
    cr.set_source_rgb(*NAVY); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_path(); cr.arc(x, y, r, 0.2 * math.pi, 0.8 * math.pi); cr.stroke()


# ---------------------------------------------------------------- items
def balloon(cr, s, v):
    col = hexc("#3D8BFF") if v == "color" else hexc("#FF4458")
    if v != "nostring":
        cr.set_source_rgb(*hexc("#8A9BAE")); cr.set_line_width(max(2, 0.014 * s))
        cr.move_to(0, 0.30 * s); cr.curve_to(-0.08 * s, 0.38 * s, 0.08 * s, 0.44 * s, 0, 0.5 * s); cr.stroke()
    cr.set_source_rgb(*col)
    cr.move_to(0, 0.24 * s); cr.line_to(-0.05 * s, 0.31 * s); cr.line_to(0.05 * s, 0.31 * s); cr.close_path(); cr.fill()
    ell(cr, 0, -0.06 * s, 0.27 * s, 0.32 * s); fill_edge(cr, col, s, 0.15)
    shine(cr, -0.1 * s, -0.17 * s, 0.06 * s, 0.1 * s, 0.55)


def fish(cr, s, v):
    cr.save()
    if v == "flip":
        cr.scale(-1, 1)
    body = hexc("#FF7AA8") if v == "color" else hexc("#3D9BFF")
    fin = hexc("#FFB020")
    cr.set_source_rgb(*fin)
    cr.move_to(-0.22 * s, 0); cr.line_to(-0.44 * s, -0.18 * s); cr.line_to(-0.40 * s, 0); cr.line_to(-0.44 * s, 0.18 * s); cr.close_path(); cr.fill()
    if v != "nofin":
        cr.move_to(-0.05 * s, -0.18 * s); cr.curve_to(0, -0.34 * s, 0.12 * s, -0.30 * s, 0.14 * s, -0.17 * s); cr.close_path(); cr.fill()
    ell(cr, 0.02 * s, 0, 0.3 * s, 0.2 * s); fill_edge(cr, body, s, 0.18)
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(0.035 * s)
    for sx in (-0.08, 0.02):
        cr.move_to(sx * s, -0.16 * s); cr.curve_to((sx + 0.04) * s, -0.05 * s, (sx + 0.04) * s, 0.05 * s, sx * s, 0.16 * s); cr.stroke()
    cr.set_source_rgb(1, 1, 1); ell(cr, 0.19 * s, -0.05 * s, 0.065 * s, 0.065 * s); cr.fill()
    cr.set_source_rgb(*NAVY); ell(cr, 0.205 * s, -0.045 * s, 0.035 * s, 0.035 * s); cr.fill()
    cr.restore()


def star(cr, s, v):
    cr.save()
    if v == "upside":
        cr.rotate(math.pi)
    R, r = 0.4 * s, 0.4 * s * 0.48
    cr.new_path()
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rad = R if k % 2 == 0 else r
        (cr.move_to if k == 0 else cr.line_to)(rad * math.cos(a), rad * math.sin(a))
    cr.close_path()
    cr.set_source_rgb(*(hexc("#FF7AA8") if v == "color" else hexc("#FFCC33"))); cr.fill_preserve()
    cr.set_source_rgb(*(hexc("#E0457A") if v == "color" else hexc("#F08A00")))
    cr.set_line_width(0.035 * s); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    if v == "upside":
        cr.rotate(math.pi)  # keep the face upright so only the points change
    w = 0.03 * s
    for i, ex in enumerate((-0.085, 0.085)):
        if v == "sleepy" or (v == "wink" and i == 1):
            shut_eye(cr, ex * s, -0.01 * s, 0.04 * s, w)
        else:
            cr.set_source_rgb(*NAVY); ell(cr, ex * s, -0.01 * s, 0.038 * s, 0.038 * s); cr.fill()
    smile(cr, 0, 0.05 * s, 0.07 * s, w)
    cr.restore()


def apple(cr, s, v):
    col = hexc("#FFC233") if v == "color" else hexc("#F2384B")
    cr.new_path()
    cr.move_to(0, -0.2 * s)
    cr.curve_to(0.18 * s, -0.34 * s, 0.42 * s, -0.22 * s, 0.36 * s, 0.06 * s)
    cr.curve_to(0.32 * s, 0.30 * s, 0.14 * s, 0.40 * s, 0, 0.32 * s)
    cr.curve_to(-0.14 * s, 0.40 * s, -0.32 * s, 0.30 * s, -0.36 * s, 0.06 * s)
    cr.curve_to(-0.42 * s, -0.22 * s, -0.18 * s, -0.34 * s, 0, -0.2 * s)
    cr.close_path()
    if v == "bite":
        cr.save(); cr.set_source_rgb(*col); cr.fill_preserve(); edge(cr, s, 0.16); cr.restore()
        # bite: three white scallops on the right side
        cr.set_source_rgb(1, 1, 1)
        for by in (-0.06, 0.06, 0.18):
            ell(cr, 0.39 * s, by * s, 0.09 * s, 0.075 * s); cr.fill()
    else:
        fill_edge(cr, col, s, 0.16)
    shine(cr, -0.18 * s, -0.08 * s, 0.05 * s, 0.1 * s, 0.5)
    cr.set_source_rgb(*hexc("#7A4A21")); cr.set_line_width(0.04 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(0, -0.2 * s); cr.curve_to(0, -0.3 * s, 0.03 * s, -0.36 * s, 0.06 * s, -0.4 * s); cr.stroke()
    if v != "noleaf":
        cr.new_path(); cr.move_to(0.05 * s, -0.31 * s)
        cr.curve_to(0.12 * s, -0.44 * s, 0.26 * s, -0.42 * s, 0.30 * s, -0.36 * s)
        cr.curve_to(0.22 * s, -0.27 * s, 0.10 * s, -0.27 * s, 0.05 * s, -0.31 * s)
        cr.close_path(); fill_edge(cr, hexc("#3FBF5A"), s, 0.12)


def car(cr, s, v):
    cr.save()
    if v == "flip":
        cr.scale(-1, 1)
    col = hexc("#FFC233") if v == "color" else hexc("#3D8BFF")
    # body
    cr.new_path()
    cr.move_to(-0.42 * s, 0.12 * s); cr.line_to(-0.42 * s, -0.02 * s)
    cr.curve_to(-0.42 * s, -0.08 * s, -0.38 * s, -0.1 * s, -0.32 * s, -0.1 * s)
    cr.line_to(-0.2 * s, -0.1 * s); cr.line_to(-0.1 * s, -0.26 * s); cr.line_to(0.16 * s, -0.26 * s)
    cr.line_to(0.28 * s, -0.1 * s); cr.line_to(0.36 * s, -0.08 * s)
    cr.curve_to(0.43 * s, -0.06 * s, 0.44 * s, 0.0, 0.44 * s, 0.04 * s)
    cr.line_to(0.44 * s, 0.12 * s); cr.close_path()
    fill_edge(cr, col, s, 0.18)
    # windows
    cr.set_source_rgb(*hexc("#CFEFFF"))
    if v == "onewindow":
        cr.move_to(-0.15 * s, -0.12 * s); cr.line_to(-0.08 * s, -0.22 * s); cr.line_to(0.14 * s, -0.22 * s); cr.line_to(0.22 * s, -0.12 * s); cr.close_path(); cr.fill()
    else:
        cr.move_to(-0.15 * s, -0.12 * s); cr.line_to(-0.08 * s, -0.22 * s); cr.line_to(0.01 * s, -0.22 * s); cr.line_to(0.01 * s, -0.12 * s); cr.close_path(); cr.fill()
        cr.move_to(0.05 * s, -0.12 * s); cr.line_to(0.05 * s, -0.22 * s); cr.line_to(0.14 * s, -0.22 * s); cr.line_to(0.22 * s, -0.12 * s); cr.close_path(); cr.fill()
    # headlight (front is +x)
    cr.set_source_rgb(*hexc("#FFF4B0")); ell(cr, 0.4 * s, 0.0, 0.035 * s, 0.03 * s); cr.fill()
    # wheels
    for wx in (-0.25, 0.26):
        ell(cr, wx * s, 0.13 * s, 0.1 * s, 0.1 * s); cr.set_source_rgb(*hexc("#2B3440")); cr.fill()
        ell(cr, wx * s, 0.13 * s, 0.045 * s, 0.045 * s); cr.set_source_rgb(*hexc("#C9D3DE")); cr.fill()
    cr.restore()


def ladybug(cr, s, v):
    body = hexc("#FFC233") if v == "color" else hexc("#F2384B")
    cr.set_source_rgb(*NAVY)
    for lx in (-1, 1):  # legs
        for ly in (-0.08, 0.06, 0.2):
            cr.set_line_width(0.03 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(lx * 0.2 * s, ly * s); cr.line_to(lx * 0.36 * s, (ly + 0.04) * s); cr.stroke()
    ell(cr, 0, -0.27 * s, 0.15 * s, 0.12 * s); cr.set_source_rgb(*NAVY); cr.fill()
    cr.set_source_rgb(1, 1, 1)
    for ex in (-0.06, 0.06):
        ell(cr, ex * s, -0.3 * s, 0.03 * s, 0.03 * s); cr.fill()
    ell(cr, 0, 0.04 * s, 0.3 * s, 0.32 * s); fill_edge(cr, body, s, 0.2)
    cr.set_source_rgb(*NAVY); cr.set_line_width(0.025 * s)
    cr.move_to(0, -0.27 * s); cr.line_to(0, 0.36 * s); cr.stroke()
    if v != "nospots":
        spots = [(-0.15, -0.08), (0.15, -0.08), (-0.18, 0.12), (0.18, 0.12), (-0.09, 0.26), (0.09, 0.26)]
        if v == "spots5":
            spots = spots[:4] + spots[5:]
        for sx, sy in spots:
            ell(cr, sx * s, sy * s, 0.055 * s, 0.055 * s); cr.fill()
    shine(cr, -0.14 * s, -0.12 * s, 0.05 * s, 0.03 * s, 0.4)


def flower(cr, s, v):
    petals = 5 if v == "petal5" else 6
    pcol = hexc("#5AB0FF") if v == "color" else hexc("#FF7AA8")
    cr.set_source_rgb(*hexc("#3FBF5A")); cr.set_line_width(0.05 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(0, 0.1 * s); cr.line_to(0, 0.46 * s); cr.stroke()
    for k in range(petals):
        a = -math.pi / 2 + k * TAU / petals
        cr.save(); cr.translate(0.2 * s * math.cos(a), -0.06 * s + 0.2 * s * math.sin(a)); cr.rotate(a)
        ell(cr, 0, 0, 0.13 * s, 0.1 * s); fill_edge(cr, pcol, s, 0.14); cr.restore()
    ccol = hexc("#8B5A2B") if v == "center" else hexc("#FFC233")
    ell(cr, 0, -0.06 * s, 0.11 * s, 0.11 * s); fill_edge(cr, ccol, s, 0.15)
    shine(cr, -0.035 * s, -0.1 * s, 0.03 * s, 0.02 * s, 0.6)


def cupcake(cr, s, v):
    # wrapper
    cr.new_path()
    cr.move_to(-0.27 * s, 0.02 * s); cr.line_to(0.27 * s, 0.02 * s); cr.line_to(0.2 * s, 0.4 * s); cr.line_to(-0.2 * s, 0.4 * s); cr.close_path()
    fill_edge(cr, hexc("#2EC4B6"), s, 0.16)
    cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(0.025 * s)
    for k in (-2, -1, 0, 1, 2):
        cr.move_to(k * 0.1 * s, 0.04 * s); cr.line_to(k * 0.075 * s, 0.38 * s); cr.stroke()
    # frosting: three stacked blobs
    fcol = hexc("#8C6BFF") if v == "color" else hexc("#FF9EC4")
    for (fx, fy, rx, ry) in ((0, -0.02, 0.32, 0.11), (0, -0.13, 0.24, 0.1), (0, -0.23, 0.14, 0.08)):
        ell(cr, fx * s, fy * s, rx * s, ry * s); fill_edge(cr, fcol, s, 0.12)
    if v != "nosprinkles":
        cols = ["#FFC233", "#3D8BFF", "#4CD964", "#FFFFFF"]
        pos = [(-0.17, -0.04, 0.5), (0.1, -0.02, -0.4), (-0.05, -0.14, 1.2), (0.14, -0.14, 0.2), (0.22, -0.03, 1.0), (-0.12, -0.22, -0.8)]
        cr.set_line_width(0.028 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for i, (px, py, a) in enumerate(pos):
            cr.set_source_rgb(*hexc(cols[i % 4]))
            cr.move_to(px * s - 0.03 * s * math.cos(a), py * s - 0.03 * s * math.sin(a))
            cr.line_to(px * s + 0.03 * s * math.cos(a), py * s + 0.03 * s * math.sin(a)); cr.stroke()
    if v != "nocherry":
        ell(cr, 0, -0.35 * s, 0.07 * s, 0.07 * s); fill_edge(cr, hexc("#E0263C"), s, 0.15)
        shine(cr, -0.02 * s, -0.37 * s, 0.018 * s, 0.018 * s, 0.7)


def sun(cr, s, v):
    cr.set_source_rgb(*hexc("#FFB020"))
    for k in range(8):
        a = k * TAU / 8
        cr.save(); cr.rotate(a)
        cr.move_to(0.3 * s, -0.06 * s); cr.line_to(0.44 * s, 0); cr.line_to(0.3 * s, 0.06 * s); cr.close_path(); cr.fill()
        cr.restore()
    ell(cr, 0, 0, 0.27 * s, 0.27 * s); fill_edge(cr, hexc("#FFD43B"), s, 0.14)
    w = 0.028 * s
    if v == "sunglasses":
        cr.set_source_rgb(*NAVY)
        for ex in (-0.09, 0.09):
            ell(cr, ex * s, -0.04 * s, 0.075 * s, 0.055 * s); cr.fill()
        cr.set_line_width(w); cr.move_to(-0.02 * s, -0.05 * s); cr.line_to(0.02 * s, -0.05 * s); cr.stroke()
    else:
        for i, ex in enumerate((-0.09, 0.09)):
            if v == "wink" and i == 1:
                shut_eye(cr, ex * s, -0.03 * s, 0.04 * s, w)
            else:
                dot_eye(cr, ex * s, -0.04 * s, 0.035 * s)
    smile(cr, 0, 0.03 * s, 0.1 * s, w)
    cr.set_source_rgba(1, 0.45, 0.45, 0.35)
    for bx in (-0.16, 0.16):
        ell(cr, bx * s, 0.05 * s, 0.045 * s, 0.03 * s); cr.fill()


def mushroom(cr, s, v):
    cr.save()
    if v == "upside":
        cr.rotate(math.pi)
    cr.new_path()
    cr.move_to(-0.1 * s, 0.0); cr.line_to(0.1 * s, 0.0)
    cr.curve_to(0.12 * s, 0.2 * s, 0.14 * s, 0.34 * s, 0.13 * s, 0.38 * s)
    cr.line_to(-0.13 * s, 0.38 * s); cr.curve_to(-0.14 * s, 0.34 * s, -0.12 * s, 0.2 * s, -0.1 * s, 0.0); cr.close_path()
    fill_edge(cr, hexc("#FFF1D6"), s, 0.15)
    col = hexc("#3D8BFF") if v == "color" else hexc("#F2384B")
    cr.new_path()
    cr.move_to(-0.4 * s, 0.04 * s)
    cr.curve_to(-0.42 * s, -0.36 * s, 0.42 * s, -0.36 * s, 0.4 * s, 0.04 * s)
    cr.curve_to(0.2 * s, 0.1 * s, -0.2 * s, 0.1 * s, -0.4 * s, 0.04 * s); cr.close_path()
    fill_edge(cr, col, s, 0.18)
    if v != "nodots":
        dots = [(-0.2, -0.08, 0.06), (0.05, -0.18, 0.07), (0.24, -0.06, 0.055)]
        if v == "lessdots":
            dots = dots[:2]
        cr.set_source_rgb(1, 1, 1)
        for dx, dy, dr in dots:
            ell(cr, dx * s, dy * s, dr * s, dr * s * 0.9); cr.fill()
    cr.restore()


def icecream(cr, s, v):
    cr.new_path()
    cr.move_to(-0.18 * s, 0.0); cr.line_to(0.18 * s, 0.0); cr.line_to(0, 0.46 * s); cr.close_path()
    fill_edge(cr, hexc("#E8A85B"), s, 0.18)
    cr.save(); cr.move_to(-0.18 * s, 0.0); cr.line_to(0.18 * s, 0.0); cr.line_to(0, 0.46 * s); cr.close_path(); cr.clip()
    cr.set_source_rgba(0.55, 0.3, 0.1, 0.45); cr.set_line_width(0.02 * s)
    for k in range(-4, 5):
        cr.move_to(k * 0.09 * s - 0.2 * s, 0); cr.line_to(k * 0.09 * s + 0.2 * s, 0.5 * s); cr.stroke()
        cr.move_to(k * 0.09 * s + 0.2 * s, 0); cr.line_to(k * 0.09 * s - 0.2 * s, 0.5 * s); cr.stroke()
    cr.restore()
    top = hexc("#8B5A2B") if v == "color" else hexc("#FF9EC4")
    if v == "onescoop":
        ell(cr, 0, -0.08 * s, 0.22 * s, 0.17 * s); fill_edge(cr, hexc("#9BE7C4"), s, 0.12)
        shine(cr, -0.08 * s, -0.14 * s, 0.04 * s, 0.025 * s, 0.6)
    else:
        ell(cr, 0, -0.04 * s, 0.22 * s, 0.14 * s); fill_edge(cr, hexc("#9BE7C4"), s, 0.12)
        ell(cr, 0, -0.24 * s, 0.18 * s, 0.14 * s); fill_edge(cr, top, s, 0.12)
        shine(cr, -0.07 * s, -0.29 * s, 0.04 * s, 0.025 * s, 0.6)


def chick(cr, s, v):
    cr.save()
    if v == "flip":
        cr.scale(-1, 1)
    body = hexc("#7CC8FF") if v == "color" else hexc("#FFD43B")
    cr.set_source_rgb(*hexc("#FF9F1C")); cr.set_line_width(0.03 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for fx in (-0.07, 0.07):
        cr.move_to(fx * s, 0.28 * s); cr.line_to(fx * s, 0.38 * s); cr.stroke()
    ell(cr, 0, 0.04 * s, 0.3 * s, 0.28 * s); fill_edge(cr, body, s, 0.15)
    # tuft
    cr.set_source_rgb(*body)
    cr.move_to(-0.02 * s, -0.22 * s); cr.curve_to(-0.04 * s, -0.34 * s, 0.06 * s, -0.34 * s, 0.03 * s, -0.22 * s); cr.fill()
    # wing
    cr.new_path(); cr.move_to(-0.18 * s, 0.02 * s)
    cr.curve_to(-0.06 * s, -0.02 * s, -0.02 * s, 0.1 * s, -0.08 * s, 0.16 * s)
    cr.curve_to(-0.14 * s, 0.17 * s, -0.2 * s, 0.1 * s, -0.18 * s, 0.02 * s); cr.close_path()
    cr.set_source_rgba(0, 0, 0, 0.1); cr.fill()
    # beak (facing +x)
    cr.set_source_rgb(*hexc("#FF9F1C"))
    cr.move_to(0.22 * s, -0.06 * s); cr.line_to(0.36 * s, -0.02 * s); cr.line_to(0.22 * s, 0.03 * s); cr.close_path(); cr.fill()
    if v == "sleepy":
        shut_eye(cr, 0.12 * s, -0.08 * s, 0.04 * s, 0.028 * s)
    else:
        dot_eye(cr, 0.12 * s, -0.09 * s, 0.04 * s)
    cr.set_source_rgba(1, 0.45, 0.45, 0.35); ell(cr, 0.06 * s, 0.02 * s, 0.04 * s, 0.025 * s); cr.fill()
    cr.restore()


def umbrella(cr, s, v):
    base = hexc("#8C6BFF") if v == "color" else hexc("#FF4D6D")
    # handle
    cr.set_source_rgb(*hexc("#5B4636")); cr.set_line_width(0.035 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    hx = -1 if v == "hookflip" else 1
    cr.move_to(0, -0.05 * s); cr.line_to(0, 0.3 * s)
    if hx > 0:
        cr.arc_negative(0.07 * s, 0.3 * s, 0.07 * s, math.pi, 0)
    else:
        cr.arc(-0.07 * s, 0.3 * s, 0.07 * s, 0, math.pi)
    cr.stroke()
    # canopy with scalloped bottom
    cr.new_path()
    cr.move_to(-0.42 * s, 0.0)
    cr.curve_to(-0.42 * s, -0.42 * s, 0.42 * s, -0.42 * s, 0.42 * s, 0.0)
    for k in range(4):
        x1 = 0.42 * s - k * 0.21 * s; x0 = x1 - 0.21 * s
        cr.curve_to(x1 - 0.05 * s, -0.07 * s, x0 + 0.05 * s, -0.07 * s, x0, 0.0)
    cr.close_path()
    fill_edge(cr, base, s, 0.18)
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(0.02 * s)
    for k in (-1, 0, 1):
        cr.move_to(0, -0.3 * s); cr.curve_to(k * 0.12 * s, -0.2 * s, k * 0.2 * s, -0.08 * s, k * 0.21 * s, -0.04 * s); cr.stroke()
    cr.set_source_rgb(*hexc("#5B4636")); ell(cr, 0, -0.33 * s, 0.025 * s, 0.025 * s); cr.fill()


def heart(cr, s, v):
    cr.save()
    if v == "upside":
        cr.rotate(math.pi)
    col = hexc("#8C6BFF") if v == "color" else hexc("#FF4D6D")
    cr.new_path()
    cr.move_to(0, 0.34 * s)
    cr.curve_to(-0.5 * s, 0.0, -0.36 * s, -0.42 * s, 0, -0.18 * s)
    cr.curve_to(0.36 * s, -0.42 * s, 0.5 * s, 0.0, 0, 0.34 * s); cr.close_path()
    fill_edge(cr, col, s, 0.16)
    shine(cr, -0.17 * s, -0.16 * s, 0.06 * s, 0.04 * s, 0.5)
    cr.restore()


DRAW = dict(balloon=balloon, fish=fish, star=star, apple=apple, car=car, ladybug=ladybug, flower=flower,
            cupcake=cupcake, sun=sun, mushroom=mushroom, icecream=icecream, chick=chick, umbrella=umbrella, heart=heart)

# odd looks by difficulty: easy -> level 1 (3x3), medium -> level 2 (4x4), hard -> level 3 (5x5)
ODD = {
    "balloon":  dict(easy=["color"], medium=["nostring"], hard=[]),
    "fish":     dict(easy=["color"], medium=["flip"], hard=["nofin"]),
    "star":     dict(easy=["color"], medium=["upside"], hard=["sleepy", "wink"]),
    "apple":    dict(easy=["color"], medium=["bite"], hard=["noleaf"]),
    "car":      dict(easy=["color"], medium=["flip"], hard=["onewindow"]),
    "ladybug":  dict(easy=["color"], medium=["nospots"], hard=["spots5"]),
    "flower":   dict(easy=["color"], medium=["center"], hard=["petal5"]),
    "cupcake":  dict(easy=["color"], medium=["nocherry"], hard=["nosprinkles"]),
    "sun":      dict(easy=[], medium=["sunglasses"], hard=["wink"]),
    "mushroom": dict(easy=["color"], medium=["nodots", "upside"], hard=["lessdots"]),
    "icecream": dict(easy=["color"], medium=["onescoop"], hard=[]),
    "chick":    dict(easy=["color"], medium=["flip"], hard=["sleepy"]),
    "umbrella": dict(easy=["color"], medium=[], hard=["hookflip"]),
    "heart":    dict(easy=["color"], medium=["upside"], hard=[]),
}

# names for titles and descriptions
NAMES = dict(balloon=("balloon", "🎈"), fish=("fish", "🐟"), star=("star", "⭐"), apple=("apple", "🍎"), car=("car", "🚗"),
             ladybug=("ladybug", "🐞"), flower=("flower", "🌸"), cupcake=("cupcake", "🧁"), sun=("sun", "☀️"),
             mushroom=("mushroom", "🍄"), icecream=("ice cream", "🍦"), chick=("chick", "🐥"), umbrella=("umbrella", "☂️"),
             heart=("heart", "❤️"))


def draw(kind, cr, s, variant="base"):
    cr.save(); cr.new_path()
    DRAW[kind](cr, s, variant)
    cr.restore(); cr.new_path()
