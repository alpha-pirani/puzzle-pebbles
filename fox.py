"""A fox cub drawn in a lifelike 3D style (gradients, fur strokes, ambient occlusion). Renders a transparent sprite."""
import math, random
import numpy as np, cv2
import cairocffi as cairo
from realistic import hexc, view, mask, noise, shade_inside, add_light, ambient_occlusion, soft_blur, contact_shadow, fur, edge_fluff, real_eye

W, H = 1000, 1100
OX, OY = 500, 600


TILT, HS = -0.09, 1.08


def at(fn):
    def p(c):
        c.save(); c.translate(OX, OY); c.new_path(); fn(c); c.restore()
    return p


def head_xf(c):
    c.translate(OX, OY - 20); c.rotate(TILT); c.scale(HS, HS); c.translate(-OX, -(OY - 20))


def ath(fn):
    def p(c):
        c.save(); head_xf(c); c.translate(OX, OY); c.new_path(); fn(c); c.restore()
    return p


def radial(cx, cy, r, stops, lx=-0.35, ly=-0.55):
    g = cairo.RadialGradient(OX + cx + lx * r, OY + cy + ly * r, r * 0.05, OX + cx + lx * r * 0.25, OY + cy + ly * r * 0.25, r * 1.15)
    for o, c in stops:
        g.add_color_stop_rgb(o, *hexc(c))
    return g


ORANGE = [(0, "#FFC987"), (0.4, "#F7822A"), (1, "#B3470D")]
CREAM = [(0, "#FFFDF8"), (0.55, "#F3E6D4"), (1, "#C8B096")]
DARK = [(0, "#5A4033"), (1, "#1E120C")]


def head_path(c):
    c.move_to(0, -300)
    c.curve_to(92, -300, 152, -268, 166, -200)
    c.curve_to(176, -160, 200, -130, 218, -95)
    c.line_to(192, -88); c.line_to(208, -62); c.line_to(176, -58)
    c.curve_to(140, -24, 82, -4, 0, 0)
    c.curve_to(-82, -4, -140, -24, -176, -58)
    c.line_to(-208, -62); c.line_to(-192, -88); c.line_to(-218, -95)
    c.curve_to(-200, -130, -176, -160, -166, -200)
    c.curve_to(-152, -268, -92, -300, 0, -300)
    c.close_path()


def face_path(c):
    c.move_to(-216, -93)
    c.curve_to(-172, -124, -122, -142, -78, -120)
    c.curve_to(-48, -106, -26, -98, 0, -98)
    c.curve_to(26, -98, 48, -106, 78, -120)
    c.curve_to(122, -142, 172, -124, 216, -93)
    c.line_to(192, -88); c.line_to(208, -62); c.line_to(176, -58)
    c.curve_to(140, -24, 82, -4, 0, 0)
    c.curve_to(-82, -4, -140, -24, -176, -58)
    c.line_to(-208, -62); c.line_to(-192, -88); c.close_path()


def ear_path(side):
    def p(c):
        c.move_to(side * 150, -232)
        c.curve_to(side * 175, -300, side * 200, -380, side * 205, -425)
        c.curve_to(side * 150, -400, side * 85, -330, side * 52, -280)
        c.close_path()
    return p


def ear_inner(side):
    def p(c):
        c.move_to(side * 138, -250)
        c.curve_to(side * 158, -300, side * 178, -360, side * 186, -392)
        c.curve_to(side * 140, -365, side * 98, -318, side * 76, -285)
        c.close_path()
    return p


def body_path(c):
    c.move_to(-95, -20)
    c.curve_to(-152, 40, -168, 182, -150, 270)
    c.curve_to(-138, 310, 138, 310, 150, 270)
    c.curve_to(168, 182, 152, 40, 95, -20)
    c.close_path()


def chest_path(c):
    c.move_to(-88, -18)
    c.curve_to(-100, 60, -62, 150, 0, 178)
    c.curve_to(62, 150, 100, 60, 88, -18)
    c.close_path()


def tail_path(c):
    c.move_to(96, 258)
    c.curve_to(250, 312, 345, 150, 282, 32)
    c.curve_to(250, -22, 196, -12, 202, 52)
    c.curve_to(214, 140, 168, 206, 104, 200)
    c.close_path()


def leg_path(side):
    def p(c):
        x = side * 56
        c.move_to(x - 31, 120); c.line_to(x - 33, 290)
        c.curve_to(x - 33, 316, x + 33, 316, x + 33, 290); c.line_to(x + 31, 120); c.close_path()
    return p


def haunch_path(side):
    def p(c):
        c.save(); c.translate(side * 122, 238); c.scale(72, 64); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    return p


def fox(mood="idle", look=(0, 0.1), seed=4):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    contact_shadow(cr, OX + 20, OY + 305, 260, 34, 0.38)

    def fill(fn, src):
        at(fn)(cr); cr.set_source(src); cr.fill()

    # ---- tail (behind)
    fill(tail_path, radial(230, 120, 190, ORANGE, lx=-0.5, ly=-0.4))
    tm = mask(W, H, at(tail_path))
    cr.save(); at(tail_path)(cr); cr.clip()
    tip = cairo.RadialGradient(OX + 262, OY + 30, 10, OX + 262, OY + 30, 95)
    tip.add_color_stop_rgba(0, 1, 0.99, 0.96, 1); tip.add_color_stop_rgba(0.55, 0.98, 0.95, 0.9, 1); tip.add_color_stop_rgba(1, 0.98, 0.95, 0.9, 0)
    cr.set_source(tip); cr.paint(); cr.restore()
    # ---- ears
    def fillh(fn, src):
        cr.save(); head_xf(cr); at(fn)(cr); cr.set_source(src); cr.fill(); cr.restore()
    for side in (-1, 1):
        fillh(ear_path(side), radial(side * 140, -320, 120, ORANGE))
        cr.save(); head_xf(cr); at(ear_path(side))(cr); cr.clip()
        tipg = cairo.LinearGradient(OX, OY - 425, OX, OY - 330)
        tipg.add_color_stop_rgba(0, 0.12, 0.07, 0.05, 1); tipg.add_color_stop_rgba(0.6, 0.18, 0.1, 0.06, 0.9); tipg.add_color_stop_rgba(1, 0.2, 0.1, 0.05, 0)
        cr.set_source(tipg); cr.paint(); cr.restore()
        fillh(ear_inner(side), radial(side * 140, -320, 90, [(0, "#FFE6EA"), (0.6, "#F4B6B0"), (1, "#C98F73")], lx=0, ly=0))
    # ---- body, haunches, chest, legs
    fill(body_path, radial(0, 120, 220, ORANGE))
    for side in (-1, 1):
        fill(haunch_path(side), radial(side * 122, 238, 80, ORANGE, lx=-0.3 * side, ly=-0.6))
    fill(chest_path, radial(0, 60, 120, CREAM, lx=-0.2, ly=-0.6))
    for side in (-1, 1):
        fill(leg_path(side), radial(side * 56, 180, 90, ORANGE, lx=-0.4, ly=-0.6))
        cr.save(); at(leg_path(side))(cr); cr.clip()
        st = cairo.LinearGradient(OX, OY + 190, OX, OY + 240)
        st.add_color_stop_rgba(0, 0.15, 0.08, 0.05, 0); st.add_color_stop_rgba(1, 0.15, 0.08, 0.05, 1)
        cr.set_source(st); cr.paint()
        pg = cairo.RadialGradient(OX + side * 56 - 10, OY + 285, 2, OX + side * 56, OY + 290, 45)
        pg.add_color_stop_rgb(0, *hexc("#4E3A30")); pg.add_color_stop_rgb(1, *hexc("#130A06"))
        cr.set_source(pg); cr.rectangle(OX + side * 56 - 40, OY + 260, 80, 60); cr.fill()
        fade = cairo.LinearGradient(OX, OY + 115, OX, OY + 185)
        fade.add_color_stop_rgba(0, 0, 0, 0, 1); fade.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(radial(0, 120, 220, ORANGE)); cr.mask(fade)
        cr.restore()
    # ---- scarf (brand teal)
    def scarf_band(c):
        c.move_to(-128, -36); c.curve_to(-126, 12, 126, 12, 128, -36); c.line_to(126, 14)
        c.curve_to(116, 62, -116, 62, -126, 14); c.close_path()
    def scarf_tail(c):
        c.move_to(40, 20); c.curve_to(70, 60, 92, 110, 88, 150); c.line_to(140, 140)
        c.curve_to(138, 96, 118, 50, 96, 14); c.close_path()
    scarf_g = lambda: radial(0, 0, 160, [(0, "#7FF0DF"), (0.45, "#22B5A3"), (1, "#0B6157")], lx=-0.4, ly=-0.7)
    fill(scarf_tail, scarf_g()); fill(scarf_band, scarf_g())
    sm = np.maximum(mask(W, H, at(scarf_band)), mask(W, H, at(scarf_tail)))
    cr.save(); at(scarf_band)(cr); at(scarf_tail)(cr); cr.clip()
    cr.set_source_rgba(*hexc("#FFD23F"), 0.95); cr.set_line_width(16)
    cr.new_path(); cr.move_to(OX - 128, OY + 2); cr.curve_to(OX - 120, OY + 40, OX + 120, OY + 40, OX + 128, OY + 2); cr.stroke()
    cr.new_path(); cr.move_to(OX + 62, OY + 98); cr.line_to(OX + 118, OY + 90); cr.stroke()
    rr = random.Random(9)
    for i in range(260):
        x = OX + rr.uniform(-130, 140); y = OY + rr.uniform(-40, 150)
        cr.set_source_rgba(1, 1, 1, rr.uniform(0.05, 0.16)) if rr.random() < 0.5 else cr.set_source_rgba(0, 0.2, 0.18, rr.uniform(0.06, 0.18))
        cr.set_line_width(2.2); cr.new_path(); cr.move_to(x, y); cr.line_to(x + 2, y + 9); cr.stroke()
    cr.restore()
    for k in range(9):
        fx = OX + 88 + k * 6.5
        cr.set_source_rgb(*hexc("#1E9C8C")); cr.set_line_width(4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.new_path(); cr.move_to(fx, OY + 146 - k * 1.2); cr.line_to(fx + 1, OY + 166 - k * 1.2); cr.stroke()
    ambient_occlusion(surf, sm, 12, 0.35)
    # ---- head
    fillh(head_path, radial(0, -170, 230, ORANGE, lx=-0.3, ly=-0.6))
    fillh(face_path, radial(0, -60, 200, CREAM, lx=-0.2, ly=-0.5))
    # forehead blaze
    cr.save(); head_xf(cr); at(head_path)(cr); cr.clip()
    bl = cairo.RadialGradient(OX, OY - 240, 5, OX, OY - 230, 70)
    bl.add_color_stop_rgba(0, 1, 0.8, 0.55, 0.45); bl.add_color_stop_rgba(1, 1, 0.8, 0.55, 0)
    cr.set_source(bl); cr.paint(); cr.restore()

    # ---- masks and lighting
    hm = mask(W, H, ath(head_path)); bm = np.clip(mask(W, H, at(body_path)) - hm - sm, 0, 1)
    lm = np.maximum(mask(W, H, at(leg_path(-1))), mask(W, H, at(leg_path(1))))
    bm = np.clip(np.maximum(bm, np.maximum(mask(W, H, at(haunch_path(-1))), mask(W, H, at(haunch_path(1))))) - hm - sm, 0, 1)
    em = np.maximum(mask(W, H, ath(ear_path(-1))), mask(W, H, ath(ear_path(1))))
    allm = np.clip(hm + bm + tm + em, 0, 1)
    for m, rad in ((tm, 30), (bm, 34), (hm, 30), (em, 14)):
        ambient_occlusion(surf, m, rad, 0.42)
    n = noise(H, W, seed)
    shade_inside(surf, allm, 0.07 * n)
    # ---- fur
    hc = (OX, OY - 120)
    fur(cr, surf, hm, 5200, lambda x, y: math.atan2(y - hc[1], x - hc[0]) * 0.75 + (-math.pi / 2) * 0.25, (7, 15), (1.0, 2.0), seed=1)
    fur(cr, surf, bm, 4200, lambda x, y: math.pi / 2 + (x - OX) / 600, (9, 18), (1.1, 2.2), seed=2)
    fur(cr, surf, tm, 3200, lambda x, y: math.atan2(y - (OY + 160), x - (OX + 170)), (12, 24), (1.3, 2.4), seed=3)
    fur(cr, surf, em, 900, lambda x, y: -math.pi / 2, (6, 12), (1.0, 1.6), seed=5)
    fur(cr, surf, lm, 1600, lambda x, y: math.pi / 2, (7, 14), (1.0, 1.8), seed=9)
    def col_at(x, y, v=view(surf).copy()):
        b, g, r, a = [int(c) for c in v[min(H - 1, max(0, y)), min(W - 1, max(0, x))]]
        a = max(a, 1)
        return (r / a, g / a, b / a)
    edge_fluff(cr, np.clip(hm, 0, 1), col_at, 900, (8, 18), seed=6)
    edge_fluff(cr, tm, col_at, 700, (12, 26), seed=7)
    edge_fluff(cr, bm, col_at, 650, (8, 16), seed=8)
    soft_blur(surf, 0.6)
    # soft key light on top of head and rim light on tail edge
    kl = np.zeros((H, W), np.float32)
    cv2.ellipse(kl, (OX - 60, OY - 250), (120, 60), -20, 0, 360, 1.0, -1)
    kl = cv2.GaussianBlur(kl, (0, 0), 40) * 0.22
    add_light(surf, hm, kl, (255, 240, 220))

    # warm rim light on the right side, cool sky light on top
    rim = np.clip(allm - cv2.GaussianBlur(np.roll(np.roll(allm, 10, 0), -14, 1), (0, 0), 5), 0, 1)
    add_light(surf, allm, rim * 0.28, (255, 214, 150))
    # ---- face (crisp)
    cr.save(); head_xf(cr)
    lid = {"idle": 0.0, "smile": 0.0, "surprise": 0.0, "think": 0.3, "happy": 0.0, "sad": 0.25}.get(mood, 0.0)
    for side in (-1, 1):
        bl = cairo.RadialGradient(OX + side * 120, OY - 95, 4, OX + side * 120, OY - 95, 48)
        bl.add_color_stop_rgba(0, 1, 0.45, 0.5, 0.42); bl.add_color_stop_rgba(1, 1, 0.45, 0.5, 0)
        cr.set_source(bl); cr.new_path(); cr.arc(OX + side * 120, OY - 95, 48, 0, 2 * math.pi); cr.fill()
        # cream eyebrow tufts
        rr2 = random.Random(20 + side)
        for i in range(70):
            bx = OX + side * (82 + rr2.uniform(-22, 22)); by = OY - 214 + rr2.uniform(-7, 7)
            cr.set_source_rgba(1, 0.97, 0.9, rr2.uniform(0.4, 0.85)); cr.set_line_width(rr2.uniform(1.2, 2.2))
            a = -math.pi / 2 + side * 0.5 + rr2.uniform(-0.3, 0.3)
            cr.new_path(); cr.move_to(bx, by); cr.line_to(bx + math.cos(a) * 12, by + math.sin(a) * 12); cr.stroke()
    for side in (-1, 1):
        ex, ey = OX + side * 80, OY - 158
        # tear marks
        cr.set_source_rgba(0.2, 0.1, 0.06, 0.35); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.new_path(); cr.move_to(ex - side * 20, ey + 32); cr.curve_to(ex - side * 30, ey + 55, ex - side * 40, ey + 70, ex - side * 50, ey + 85); cr.stroke()
        real_eye(cr, ex, ey, 42, 47 if mood != "surprise" else 51, look, lid, iris=("#170A03", "#6B3A12", "#E7A23D", "#4A2508"), happy=(mood == "happy"))
    # muzzle and nose
    mz = cairo.RadialGradient(OX - 10, OY - 78, 5, OX, OY - 60, 80)
    mz.add_color_stop_rgba(0, 1, 1, 1, 0.5); mz.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(mz); cr.save(); cr.translate(OX, OY - 58); cr.scale(78, 50); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.save(); cr.translate(OX, OY - 82)
    cr.new_path(); cr.move_to(-24, -10); cr.curve_to(-24, -22, 24, -22, 24, -10); cr.curve_to(22, 6, 8, 16, 0, 18); cr.curve_to(-8, 16, -22, 6, -24, -10); cr.close_path()
    ng = cairo.RadialGradient(-6, -12, 1, 0, -2, 30); ng.add_color_stop_rgb(0, *hexc("#5A4A44")); ng.add_color_stop_rgb(1, *hexc("#0E0807"))
    cr.set_source(ng); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.7); cr.save(); cr.translate(-7, -12); cr.scale(8, 4); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgb(0.03, 0.02, 0.02)
    for sx in (-10, 10):
        cr.save(); cr.translate(sx, 0); cr.scale(5, 3); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.restore()
    cr.set_source_rgba(0.22, 0.12, 0.09, 0.9); cr.set_line_width(4.2); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_path(); cr.move_to(OX, OY - 64); cr.line_to(OX, OY - 50); cr.stroke()
    if mood == "surprise":
        cr.save(); cr.translate(OX, OY - 32); cr.scale(13, 15); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*hexc("#3A0E12")); cr.fill()
    elif mood in ("happy", "smile"):
        cr.new_path(); cr.move_to(OX - 34, OY - 52); cr.curve_to(OX - 30, OY - 10, OX + 30, OY - 10, OX + 34, OY - 52); cr.close_path()
        cr.set_source_rgb(*hexc("#4A1418")); cr.fill_preserve(); cr.save(); cr.clip()
        cr.set_source_rgb(*hexc("#E86A7A")); cr.save(); cr.translate(OX, OY - 22); cr.scale(20, 12); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill(); cr.restore()
    elif mood == "sad":
        cr.new_path(); cr.move_to(OX - 26, OY - 30); cr.curve_to(OX - 12, OY - 48, OX + 12, OY - 48, OX + 26, OY - 30); cr.stroke()
    else:
        cr.new_path(); cr.move_to(OX, OY - 50); cr.curve_to(OX - 6, OY - 40, OX - 20, OY - 40, OX - 28, OY - 50); cr.stroke()
        cr.new_path(); cr.move_to(OX, OY - 50); cr.curve_to(OX + 6, OY - 40, OX + 20, OY - 40, OX + 28, OY - 50); cr.stroke()
    cr.set_source_rgba(0.25, 0.15, 0.1, 0.45)
    for side in (-1, 1):
        for i in range(3):
            cr.new_path(); cr.arc(OX + side * (36 + i * 10), OY - 62 + i * 7, 2.2, 0, 2 * math.pi); cr.fill()
    cr.restore()
    surf.flush()
    return surf


if __name__ == "__main__":
    import sys
    fox(sys.argv[1] if len(sys.argv) > 1 else "idle").write_to_png("stills/fox_test.png")
