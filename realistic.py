"""Helpers for a more lifelike look in cairo: numpy access, noise, fur strokes, ambient occlusion, soft shadows."""
import math, random
import numpy as np, cv2
import cairocffi as cairo


def hexc(h, a=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)


def view(surf):
    """Writable BGRA uint8 view of a cairo surface (premultiplied)."""
    surf.flush()
    return np.ndarray((surf.get_height(), surf.get_width(), 4), np.uint8, buffer=surf.get_data())


def mask(W, H, path_fn, blur=0.0):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s); path_fn(c); c.set_source_rgba(1, 1, 1, 1); c.fill()
    m = view(s)[:, :, 3].astype(np.float32) / 255.0
    if blur > 0:
        m = cv2.GaussianBlur(m, (0, 0), blur)
    return m


def noise(H, W, seed=0, octaves=((6, 0.45), (24, 0.3), (90, 0.25))):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    for cells, amp in octaves:
        small = r.standard_normal((max(2, H // cells), max(2, W // cells))).astype(np.float32)
        out += cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC) * amp
    return out / (np.abs(out).max() + 1e-6)


def shade_inside(surf, m, gain):
    """Multiply colours inside mask m by (1 + gain) where gain is an HxW float array (negative darkens)."""
    v = view(surf)
    f = 1.0 + gain * m
    for ch in range(3):
        v[:, :, ch] = np.clip(v[:, :, ch].astype(np.float32) * f, 0, v[:, :, 3]).astype(np.uint8)
    surf.mark_dirty()


def add_light(surf, m, amount, color=(255, 255, 255)):
    """Add light (amount HxW 0..1) inside mask m."""
    v = view(surf)
    a = (amount * m)[..., None]
    rgb = v[:, :, :3].astype(np.float32)
    col = np.array(color[::-1], np.float32)[None, None, :] * (v[:, :, 3:4].astype(np.float32) / 255.0)
    v[:, :, :3] = np.clip(rgb * (1 - a) + col * a, 0, 255).astype(np.uint8)
    surf.mark_dirty()


def ambient_occlusion(surf, m, radius=26, strength=0.4):
    inner = cv2.GaussianBlur(m, (0, 0), radius)
    ao = np.clip((1 - inner) * 2.0, 0, 1)
    shade_inside(surf, m, -strength * ao)


def soft_blur(surf, sigma=0.7):
    v = view(surf)
    v[:] = cv2.GaussianBlur(v, (0, 0), sigma)
    surf.mark_dirty()


def contact_shadow(cr, cx, cy, rx, ry, alpha=0.35):
    g = cairo.RadialGradient(0, 0, 0.0, 0, 0, 1.0)
    g.add_color_stop_rgba(0, 0.08, 0.12, 0.1, alpha); g.add_color_stop_rgba(0.6, 0.08, 0.12, 0.1, alpha * 0.45); g.add_color_stop_rgba(1, 0.08, 0.12, 0.1, 0)
    cr.save(); cr.translate(cx, cy); cr.scale(rx, ry); cr.set_source(g); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()


def sample_points(m, n, seed=0, thresh=0.5):
    ys, xs = np.nonzero(m > thresh)
    if len(xs) == 0:
        return []
    r = np.random.default_rng(seed)
    idx = r.integers(0, len(xs), n)
    return list(zip(xs[idx], ys[idx]))


def fur(cr, surf, m, n, flow, length=(8, 18), width=(1.2, 2.2), seed=1, var=0.12, alpha=(0.35, 0.7)):
    """Fur strokes inside mask m. flow(x, y) -> angle. Colour sampled from the surface under each stroke."""
    v = view(surf).copy()
    r = random.Random(seed)
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for x, y in sample_points(m, n, seed):
        b, g, rr, a = [int(c) for c in v[y, x]]
        if a < 30:
            continue
        col = (rr / a, g / a, b / a)
        k = 1 + r.uniform(-var, var * 1.3)
        col = tuple(min(1, max(0, c * k)) for c in col)
        ang = flow(x, y) + r.uniform(-0.25, 0.25)
        L = r.uniform(*length)
        cr.set_source_rgba(*col, r.uniform(*alpha)); cr.set_line_width(r.uniform(*width))
        cr.new_path(); cr.move_to(x, y)
        cr.curve_to(x + math.cos(ang) * L * 0.4, y + math.sin(ang) * L * 0.4,
                    x + math.cos(ang + 0.15) * L * 0.8, y + math.sin(ang + 0.15) * L * 0.8,
                    x + math.cos(ang + 0.2) * L, y + math.sin(ang + 0.2) * L)
        cr.stroke()
    cr.restore()


def edge_fluff(cr, m, color, n=700, length=(10, 24), seed=2, width=(1.4, 2.6), outward_bias=1.0, alpha=0.85):
    """Short strokes leaving the silhouette edge outward, for a furry outline."""
    mu8 = (m > 0.5).astype(np.uint8)
    cnts, _ = cv2.findContours(mu8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cnts:
        return
    pts = np.concatenate([c[:, 0, :] for c in cnts])
    cy, cx = np.argwhere(mu8).mean(0)
    r = random.Random(seed)
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x, y = pts[r.randrange(len(pts))]
        ang = math.atan2(y - cy, x - cx) * outward_bias + r.uniform(-0.5, 0.5)
        L = r.uniform(*length)
        c = color(x, y) if callable(color) else color
        cr.set_source_rgba(*c, alpha); cr.set_line_width(r.uniform(*width))
        cr.new_path(); cr.move_to(x - math.cos(ang) * 4, y - math.sin(ang) * 4)
        cr.curve_to(x + math.cos(ang) * L * 0.5, y + math.sin(ang) * L * 0.5, x + math.cos(ang + 0.2) * L * 0.8, y + math.sin(ang + 0.2) * L * 0.8,
                    x + math.cos(ang + 0.3) * L, y + math.sin(ang + 0.3) * L)
        cr.stroke()
    cr.restore()


def real_eye(cr, cx, cy, rx, ry, look=(0, 0), lid=0.0, iris=("#1A0D05", "#5B3414", "#B87830", "#3A1E08"), liner=(0.08, 0.05, 0.04),
             lid_col=("#E8812F", "#C9671F"), sclera=False, happy=False):
    """Animal-style realistic eye: dark liner, large iris, pupil, wet catchlights, eyelid shading."""
    cr.save(); cr.translate(cx, cy)
    if happy:
        cr.set_source_rgb(*liner); cr.set_line_width(rx * 0.22); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.new_path(); cr.arc(0, ry * 0.45, rx * 0.95, math.pi * 1.15, math.pi * 1.85); cr.stroke(); cr.restore(); return
    def eye_path():
        cr.new_path(); cr.save(); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    # liner / rim
    cr.save(); cr.scale(1.12, 1.1); eye_path(); cr.restore()
    cr.set_source_rgb(*liner); cr.fill()
    cr.save(); eye_path(); cr.clip()
    if sclera:
        cr.set_source_rgb(0.95, 0.95, 0.93); cr.paint()
    lx, ly = look
    ir = min(rx, ry) * (0.78 if sclera else 1.02)
    ix, iy = lx * rx * 0.25, ly * ry * 0.2
    g = cairo.RadialGradient(ix, iy, 1, ix, iy, ir)
    g.add_color_stop_rgb(0, *hexc(iris[0])); g.add_color_stop_rgb(0.35, *hexc(iris[1])); g.add_color_stop_rgb(0.78, *hexc(iris[2])); g.add_color_stop_rgb(1, *hexc(iris[3]))
    cr.set_source(g); cr.new_path(); cr.arc(ix, iy, ir, 0, 2 * math.pi); cr.fill()
    rnd = random.Random(int(cx * 7 + cy))
    cr.set_line_width(max(0.8, ir * 0.03))
    for k in range(40):
        a = k * math.pi / 20 + rnd.uniform(-0.05, 0.05)
        cr.set_source_rgba(1, 0.85, 0.55, rnd.uniform(0.08, 0.22))
        cr.new_path(); cr.move_to(ix + math.cos(a) * ir * 0.42, iy + math.sin(a) * ir * 0.42)
        cr.line_to(ix + math.cos(a) * ir * rnd.uniform(0.75, 0.95), iy + math.sin(a) * ir * rnd.uniform(0.75, 0.95)); cr.stroke()
    cr.set_source_rgb(0.02, 0.01, 0.01); cr.new_path(); cr.arc(ix, iy, ir * 0.42, 0, 2 * math.pi); cr.fill()
    # top shadow from the lid, bottom reflected light
    sg = cairo.LinearGradient(0, -ry, 0, 0)
    sg.add_color_stop_rgba(0, 0, 0, 0, 0.55); sg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(sg); cr.paint()
    bg = cairo.RadialGradient(ix, iy + ir * 0.6, 1, ix, iy + ir * 0.6, ir * 0.7)
    bg.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.35); bg.add_color_stop_rgba(1, 1, 0.75, 0.4, 0)
    cr.set_source(bg); cr.paint()
    # catchlights
    cr.set_source_rgba(1, 1, 1, 0.95); cr.save(); cr.translate(ix + ir * 0.32, iy - ir * 0.38); cr.scale(ir * 0.26, ir * 0.2); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.6); cr.new_path(); cr.arc(ix - ir * 0.35, iy + ir * 0.35, ir * 0.09, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.18); cr.set_line_width(ir * 0.08); cr.new_path(); cr.arc(0, 0, min(rx, ry) * 0.8, math.pi * 1.05, math.pi * 1.4); cr.stroke()
    # eyelid
    if lid > 0.01:
        top = -ry + lid * 2 * ry
        lg = cairo.LinearGradient(0, -ry, 0, top)
        lg.add_color_stop_rgb(0, *hexc(lid_col[0])); lg.add_color_stop_rgb(1, *hexc(lid_col[1]))
        cr.new_path(); cr.move_to(-rx * 1.2, -ry * 1.2); cr.line_to(rx * 1.2, -ry * 1.2); cr.line_to(rx * 1.2, top)
        cr.curve_to(rx * 0.4, top + ry * 0.12, -rx * 0.4, top + ry * 0.12, -rx * 1.2, top); cr.close_path()
        cr.set_source(lg); cr.fill()
        cr.set_source_rgb(*liner); cr.set_line_width(rx * 0.1)
        cr.new_path(); cr.move_to(-rx * 1.2, top); cr.curve_to(-rx * 0.4, top + ry * 0.12, rx * 0.4, top + ry * 0.12, rx * 1.2, top); cr.stroke()
    cr.restore(); cr.restore()
