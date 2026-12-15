"""Pebble v4: a lifelike river-stone creature (stone texture, specks, quartz vein, moss) with a real seedling sprout."""
import math, random
import numpy as np, cv2
import cairocffi as cairo
from realistic import hexc, view, mask, noise, shade_inside, add_light, ambient_occlusion, soft_blur, contact_shadow, real_eye

W, H = 1000, 1100
OX, OY = 500, 640
S = 3.0  # scale of the old Pebble coordinates


def at(fn):
    def p(c):
        c.save(); c.translate(OX, OY); c.scale(S, S); c.new_path(); fn(c); c.restore()
    return p


def body_path(c):
    c.move_to(-90, 22)
    c.curve_to(-93, -52, -52, -80, 0, -80)
    c.curve_to(52, -80, 93, -52, 90, 22)
    c.curve_to(88, 64, 50, 77, 0, 77)
    c.curve_to(-50, 77, -88, 64, -90, 22)
    c.close_path()


def ell(cx, cy, rx, ry, rot=0.0):
    def p(c):
        c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    return p


STONE = [(0, "#E9FFF9"), (0.35, "#7FE3D1"), (0.75, "#2EA796"), (1, "#136A5F")]


def stone_fill(cr, fn, cx, cy, r, lx=-0.4, ly=-0.55):
    g = cairo.RadialGradient(OX + (cx + lx * r) * S, OY + (cy + ly * r) * S, r * 0.05 * S, OX + (cx + lx * r * 0.25) * S, OY + (cy + ly * r * 0.25) * S, r * 1.15 * S)
    for o, c in STONE:
        g.add_color_stop_rgb(o, *hexc(c))
    at(fn)(cr); cr.set_source(g); cr.fill()


def texture(surf, m, seed):
    n = noise(H, W, seed, ((10, 0.3), (40, 0.4), (120, 0.3)))
    shade_inside(surf, m, 0.06 * n)
    # marble swirls
    n2 = noise(H, W, seed + 5, ((60, 0.6), (160, 0.4)))
    veins = np.exp(-np.abs(np.sin(n2 * 4.0)) * 16.0).astype(np.float32)
    veins = cv2.GaussianBlur(veins, (0, 0), 2.2)
    add_light(surf, m, veins * 0.32, (236, 255, 250))
    cloud = np.clip(noise(H, W, seed + 9, ((50, 0.6), (150, 0.4))), -1, 1)
    add_light(surf, m, np.clip(cloud, 0, 1) * 0.12, (200, 255, 240))
    shade_inside(surf, m, -0.08 * np.clip(-cloud, 0, 1))
    cr = cairo.Context(surf)
    r = random.Random(seed)
    ys, xs = np.nonzero(m > 0.6)
    for i in range(int(len(xs) / 1500)):
        k = r.randrange(len(xs)); x, y = xs[k], ys[k]
        cr.set_source_rgba(*hexc("#FFE48A"), r.uniform(0.55, 0.95))
        cr.new_path(); cr.arc(x, y, r.uniform(0.8, 1.8), 0, 2 * math.pi); cr.fill()


def pebble(mood="idle", look=(0, 0.1), seed=11, with_arms=True, with_face=True, with_shadow=True):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if with_shadow:
        contact_shadow(cr, OX + 15, OY + 82 * S, 330, 40, 0.4)
    # arms (small pebbles) and feet
    for side in (-1, 1):
        if with_arms:
            stone_fill(cr, ell(side * 92, 32, 15, 23, side * -0.45), side * 92, 32, 26)
        stone_fill(cr, ell(side * 40, 72, 26, 13), side * 40, 72, 28, ly=-0.8)
    stone_fill(cr, body_path, 0, 0, 105)
    bm = mask(W, H, at(body_path))
    limbs = np.zeros_like(bm)
    for side in (-1, 1):
        if with_arms:
            limbs = np.maximum(limbs, mask(W, H, at(ell(side * 92, 32, 15, 23, side * -0.45))))
        limbs = np.maximum(limbs, mask(W, H, at(ell(side * 40, 72, 26, 13))))
    limbs = np.clip(limbs - bm, 0, 1)
    allm = np.maximum(bm, limbs)
    texture(surf, allm, seed)
    # quartz vein
    vein = np.zeros((H, W), np.float32)
    pts = [(OX + (x * S), OY + ((-30 + 14 * math.sin(x / 22.0)) + x * 0.25) * S) for x in range(-95, 96, 3)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cv2.line(vein, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, 9)
    vein = cv2.GaussianBlur(vein, (0, 0), 4) * 0.0
    add_light(surf, bm, vein, (236, 244, 240))
    # moss at the base
    cr = cairo.Context(surf)
    r = random.Random(seed + 3)
    cr.save(); at(body_path)(cr); cr.clip()
    for i in range(1400):
        a = r.uniform(0.15, 0.95) * math.pi
        rr = r.uniform(0.8, 1.0)
        x = OX + math.cos(a) * 88 * rr * S
        y = OY + (8 + math.sin(a) * 66 * rr) * S
        if r.random() < 0.25 and math.sin(a) > 0.45 and abs(math.cos(a)) > 0.6 and rr > 0.9:
            cr.set_source_rgba(*r.choice([hexc("#5E8C3A"), hexc("#7FAE4C"), hexc("#3F6A2A"), hexc("#9CC45E")]), r.uniform(0.5, 0.9))
            cr.new_path(); cr.arc(x + r.uniform(-12, 12), y + r.uniform(-10, 6), r.uniform(1.5, 4.5), 0, 2 * math.pi); cr.fill()
    cr.restore()
    ambient_occlusion(surf, bm, 40, 0.38)
    ambient_occlusion(surf, limbs, 14, 0.35)
    soft_blur(surf, 0.5)
    # wet-stone sheen
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (OX - int(44 * S), OY - int(48 * S)), (int(34 * S), int(18 * S)), -30, 0, 360, 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 22) * 0.55
    add_light(surf, bm, sh)
    sp = np.zeros((H, W), np.float32)
    cv2.ellipse(sp, (OX - int(50 * S), OY - int(56 * S)), (int(13 * S), int(6 * S)), -30, 0, 360, 1.0, -1)
    add_light(surf, bm, cv2.GaussianBlur(sp, (0, 0), 3) * 0.85)
    glow = np.zeros((H, W), np.float32)
    cv2.ellipse(glow, (OX + int(10 * S), OY + int(62 * S)), (int(70 * S), int(18 * S)), 0, 0, 360, 1.0, -1)
    add_light(surf, bm, cv2.GaussianBlur(glow, (0, 0), 30) * 0.35, (170, 255, 235))
    rim = np.clip(bm - cv2.GaussianBlur(np.roll(np.roll(bm, -10, 0), -12, 1), (0, 0), 6), 0, 1) * 0.45
    add_light(surf, bm, rim, (255, 236, 200))

    cr = cairo.Context(surf)
    # ---- seedling sprout
    cr.save(); cr.translate(OX, OY - 78 * S)
    cr.set_source_rgba(0.22, 0.15, 0.08, 0.55); cr.save(); cr.scale(26, 7); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    sg = cairo.LinearGradient(-8, 0, 8, 0)
    sg.add_color_stop_rgb(0, *hexc("#6E9A3E")); sg.add_color_stop_rgb(0.5, *hexc("#C8E39A")); sg.add_color_stop_rgb(1, *hexc("#5E8A34"))
    cr.set_source(sg); cr.set_line_width(13); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_path(); cr.move_to(0, 0); cr.curve_to(4, -30, -6, -55, 0, -82); cr.stroke()
    for side, ang, size in ((-1, 0.5, 1.0), (1, 0.7, 1.1)):
        cr.save(); cr.translate(0, -80); cr.rotate(side * ang); cr.scale(side * size * 2.6, size * 2.6)
        cr.new_path(); cr.move_to(0, 0); cr.curve_to(6, -22, 34, -26, 44, -8); cr.curve_to(36, 9, 12, 10, 0, 0); cr.close_path()
        lg = cairo.LinearGradient(4, -22, 34, 10)
        lg.add_color_stop_rgb(0, *hexc("#D4F0A0")); lg.add_color_stop_rgb(0.45, *hexc("#7DBB48")); lg.add_color_stop_rgb(1, *hexc("#3E7A2A"))
        cr.set_source(lg); cr.fill_preserve()
        cr.set_source_rgba(0.2, 0.35, 0.12, 0.5); cr.set_line_width(0.6); cr.stroke()
        cr.set_source_rgba(0.92, 1, 0.82, 0.65); cr.set_line_width(0.9)
        cr.new_path(); cr.move_to(3, -1); cr.curve_to(14, -9, 27, -10, 40, -7); cr.stroke()
        cr.set_line_width(0.45)
        for vx in (12, 20, 28, 34):
            cr.new_path(); cr.move_to(vx, -7); cr.line_to(vx + 3, -14); cr.stroke()
            cr.new_path(); cr.move_to(vx, -6); cr.line_to(vx + 4, 1); cr.stroke()
        hg = cairo.RadialGradient(18, -12, 0.5, 18, -12, 10); hg.add_color_stop_rgba(0, 1, 1, 1, 0.5); hg.add_color_stop_rgba(1, 1, 1, 1, 0)
        cr.set_source(hg); cr.new_path(); cr.arc(18, -12, 10, 0, 2 * math.pi); cr.fill()
        cr.restore()
    # tiny flower between the leaves
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        pg = cairo.RadialGradient(math.cos(a) * 14, -96 + math.sin(a) * 14, 1, math.cos(a) * 14, -96 + math.sin(a) * 14, 13)
        pg.add_color_stop_rgb(0, *hexc("#FFE1EC")); pg.add_color_stop_rgb(1, *hexc("#FF7FA8"))
        cr.set_source(pg); cr.new_path(); cr.arc(math.cos(a) * 14, -96 + math.sin(a) * 14, 11, 0, 2 * math.pi); cr.fill()
    cg = cairo.RadialGradient(-2, -98, 1, 0, -96, 9); cg.add_color_stop_rgb(0, *hexc("#FFF3A6")); cg.add_color_stop_rgb(1, *hexc("#F2A300"))
    cr.set_source(cg); cr.new_path(); cr.arc(0, -96, 8, 0, 2 * math.pi); cr.fill()
    cr.restore()

    if not with_face:
        for side in (-1, 1):
            bl = cairo.RadialGradient(OX + side * 60 * S, OY + 17 * S, 4, OX + side * 60 * S, OY + 17 * S, 50)
            bl.add_color_stop_rgba(0, 1, 0.42, 0.58, 0.62); bl.add_color_stop_rgba(1, 1, 0.42, 0.58, 0)
            cr.set_source(bl); cr.new_path(); cr.arc(OX + side * 60 * S, OY + 17 * S, 50, 0, 2 * math.pi); cr.fill()
        surf.flush()
        return surf
    # ---- face
    lid = {"idle": 0.0, "surprise": 0.0, "think": 0.3, "happy": 0.0}.get(mood, 0.0)
    for side in (-1, 1):
        ex, ey = OX + side * 32 * S, OY - 14 * S
        so = cairo.RadialGradient(ex, ey + 6, 20, ex, ey + 6, 85)
        so.add_color_stop_rgba(0, 0.0, 0.25, 0.22, 0.22); so.add_color_stop_rgba(1, 0.0, 0.25, 0.22, 0)
        cr.set_source(so); cr.new_path(); cr.arc(ex, ey + 6, 85, 0, 2 * math.pi); cr.fill()
        real_eye(cr, ex, ey, 54, 62 if mood != "surprise" else 68, look, lid, iris=("#170A03", "#6B3A12", "#E7A23D", "#4A2508"),
                 liner=(0.05, 0.2, 0.18), lid_col=("#9DEBDC", "#4CC2B0"), sclera=True, happy=(mood == "happy"))
        bl = cairo.RadialGradient(OX + side * 60 * S, OY + 17 * S, 4, OX + side * 60 * S, OY + 17 * S, 50)
        bl.add_color_stop_rgba(0, 1, 0.42, 0.58, 0.62); bl.add_color_stop_rgba(1, 1, 0.42, 0.58, 0)
        cr.set_source(bl); cr.new_path(); cr.arc(OX + side * 60 * S, OY + 17 * S, 50, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0.04, 0.3, 0.27, 0.75); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        bx, by = OX + side * 32 * S, OY - 44 * S
        cr.new_path(); cr.move_to(bx - 26, by + 4); cr.curve_to(bx - 10, by - 8, bx + 10, by - 8, bx + 26, by + (2 if mood != "surprise" else -6)); cr.stroke()
    my = OY + 20 * S
    if mood in ("happy", "smile"):
        cr.new_path(); cr.move_to(OX - 60, my - 6); cr.curve_to(OX - 50, my + 70, OX + 50, my + 70, OX + 60, my - 6); cr.curve_to(OX + 20, my + 4, OX - 20, my + 4, OX - 60, my - 6); cr.close_path()
        cr.set_source_rgb(*hexc("#3E1015")); cr.fill_preserve(); cr.save(); cr.clip()
        cr.set_source_rgb(*hexc("#D9667A")); cr.save(); cr.translate(OX, my + 45); cr.scale(34, 18); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill(); cr.restore()
    elif mood == "surprise":
        cr.save(); cr.translate(OX, my + 14); cr.scale(20, 26); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*hexc("#2E0B10")); cr.fill()
    else:
        cr.set_source_rgba(0.12, 0.17, 0.16, 0.85); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.new_path(); cr.move_to(OX - 38, my); cr.curve_to(OX - 14, my + 26, OX + 14, my + 26, OX + 38, my); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(5)
        cr.new_path(); cr.move_to(OX - 20, my + 32); cr.curve_to(OX - 6, my + 38, OX + 6, my + 38, OX + 20, my + 32); cr.stroke()
    surf.flush()
    return surf


if __name__ == "__main__":
    import sys
    pebble(sys.argv[1] if len(sys.argv) > 1 else "idle").write_to_png("stills/pebble4_test.png")


def render_arm(seed=13):
    """One textured stone arm, cropped to a small sprite centred on the arm."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    stone_fill(cr, ell(0, 0, 15, 23), 0, 0, 26)
    m = mask(W, H, at(ell(0, 0, 15, 23)))
    texture(surf, m, seed)
    ambient_occlusion(surf, m, 14, 0.35)
    soft_blur(surf, 0.5)
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (OX - 14, OY - 30), (14, 24), -20, 0, 360, 1.0, -1)
    add_light(surf, m, cv2.GaussianBlur(sh, (0, 0), 8) * 0.5)
    v = view(surf)
    crop = v[OY - 85:OY + 85, OX - 60:OX + 60].copy()
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, 120, 170)
    view(out)[:] = crop; out.mark_dirty()
    return out
