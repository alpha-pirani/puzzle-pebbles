"""The look of the channel art (thumbnails, banner, profile picture): sticker outlines, puzzle pieces, glow backgrounds."""
import random

import cairocffi as cairo
import cv2
import numpy as np

import fox as F
import render as R

hexc, NAVY, WHITE = R.hexc, R.NAVY, R.WHITE
FONT = R.FONT


def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def arr(s):
    s.flush()
    return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(s.get_height(), s.get_width(), 4)


def sticker(cr, w, h, fn, edge=14, col=WHITE, shadow=0.35, drop=16):
    """Draw fn on its own layer, then paint it with a thick clean outline and a soft shadow, like a paper sticker."""
    s, c = surf(w, h); fn(c); a = arr(s)[:, :, 3].copy()
    a = np.where(a > 110, 255, 0).astype(np.uint8)          # ignore soft ground shadows
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * edge + 1, 2 * edge + 1))
    big = np.where(cv2.GaussianBlur(cv2.dilate(a, k), (0, 0), max(2, edge * 0.45)) > 120, 255, 0).astype(np.uint8)   # smooth, even rim
    big = cv2.GaussianBlur(big, (0, 0), 1.3)
    if shadow:
        q = cv2.resize(big, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 5), (w, h))
        q = np.roll(q, drop, axis=0); q[:drop] = 0
        _mask(cr, q, (0.04, 0.05, 0.2), shadow)
    _mask(cr, big, col, 1.0)
    cr.set_source_surface(s); cr.paint()


def _mask(cr, m, col, alpha):
    h, w = m.shape; stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    buf = np.zeros((h, stride), np.uint8); buf[:, :w] = m
    ms = cairo.ImageSurface(cairo.FORMAT_A8, w, h, bytearray(buf.tobytes()), stride)
    cr.set_source_rgba(*col, alpha); cr.mask_surface(ms, 0, 0)


def piece_path(cr, x, y, w, h, tabs=(1, 1, -1, -1), r=None):
    """Puzzle piece: tabs = top, right, bottom, left; 1 knob out, -1 hole, 0 flat."""
    r = r or min(w, h) * 0.07
    pts = [(x, y, 1, 0, w), (x + w, y, 0, 1, h), (x + w, y + h, -1, 0, w), (x, y + h, 0, -1, h)]
    k = min(w, h) * 0.125
    cr.new_path()
    for i, (px, py, dx, dy, L) in enumerate(pts):
        nx, ny = dy, -dx                       # outward normal
        def at(u, v): return px + dx * u + nx * v, py + dy * u + ny * v
        (cr.move_to if i == 0 else cr.line_to)(*at(r, 0))
        t = tabs[i]
        if t:
            m = L / 2
            cr.line_to(*at(m - k * 0.75, 0))
            cr.curve_to(*at(m - k * 0.45, 0), *at(m - k * 0.55, t * k * 0.35), *at(m - k * 0.85, t * k * 0.75))
            cr.curve_to(*at(m - k * 1.45, t * k * 1.55), *at(m - k * 0.75, t * k * 2.15), *at(m, t * k * 2.15))
            cr.curve_to(*at(m + k * 0.75, t * k * 2.15), *at(m + k * 1.45, t * k * 1.55), *at(m + k * 0.85, t * k * 0.75))
            cr.curve_to(*at(m + k * 0.55, t * k * 0.35), *at(m + k * 0.45, 0), *at(m + k * 0.75, 0))
        cr.line_to(*at(L - r, 0))
        qx, qy = at(L, 0); ex, ey = px + dx * L - nx * r, py + dy * L - ny * r
        cx, cy = at(L - r, 0)
        cr.curve_to(cx + (qx - cx) * .55, cy + (qy - cy) * .55, ex + (qx - ex) * .55, ey + (qy - ey) * .55, ex, ey)
    cr.close_path()


def piece(cr, x, y, w, h, col, dark, tabs=(1, 1, -1, -1), shine=True):
    piece_path(cr, x, y, w, h, tabs)
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *hexc(col)); g.add_color_stop_rgb(1, *hexc(dark))
    cr.set_source(g); cr.fill_preserve()
    cr.save(); cr.clip_preserve()
    if shine:
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(min(w, h) * 0.07); cr.stroke_preserve()
    cr.restore(); cr.new_path()


def glow(cr, w, h, light, dark, cx=None, cy=None, r=None):
    cx = w / 2 if cx is None else cx; cy = h * 0.58 if cy is None else cy; r = r or w * 0.62
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgb(0, *hexc(light)); g.add_color_stop_rgb(1, *hexc(dark))
    cr.set_source(g); cr.paint()


def pattern(cr, w, h, alpha=0.09, size=120, seed=3):
    """Faint puzzle pieces all over the background: the channel's own texture."""
    rng = random.Random(seed)
    for j, y in enumerate(range(-40, h + size, int(size * 1.75))):
        for x in range(-40 + (j % 2) * int(size * 0.95), w + size, int(size * 1.9)):
            cr.save(); cr.translate(x, y); cr.rotate(rng.uniform(-0.6, 0.6))
            piece_path(cr, -size / 2, -size / 2, size, size, [rng.choice((1, -1)) for _ in range(4)])
            cr.set_source_rgba(1, 1, 1, alpha); cr.fill(); cr.restore()


def tw(cr, s, size):
    cr.select_font_face(FONT, 0, 1); cr.set_font_size(size); return cr.text_extents(s)[4]


def rich(cr, parts, cx, cy, size, maxw=None, ow=0.16, rot=0.0):
    """One line in several colors with a dark outline. parts: [(text, color)]"""
    while maxw and sum(tw(cr, s, size) for s, _ in parts) > maxw:
        size -= 2
    total = sum(tw(cr, s, size) for s, _ in parts)
    cr.select_font_face(FONT, 0, 1); cr.set_font_size(size)
    base = size * 0.35
    cr.save(); cr.translate(cx, cy); cr.rotate(rot)
    for pas in range(3):
        x = -total / 2
        for s, col in parts:
            cr.move_to(x, base + (size * 0.05 if pas == 0 else 0)); cr.text_path(s)
            if pas < 2:
                cr.set_source_rgb(*NAVY); cr.set_line_join(1); cr.set_line_width(size * (ow + (0.03 if pas == 0 else 0))); cr.stroke()
            else:
                cr.set_source_rgb(*hexc(col)); cr.fill()
            x += tw(cr, s, size)
    cr.restore()
    return size


def peb(cr, x, y, s, mood="idle", arms="side", look=(0.1, 0.0), lens=0.0, rot=0.0, wave=1.2):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    R.pebble2(cr, 0, 0, s, 0.6, mood, look, arms, lens, wave=wave, shadow=False); cr.restore()


_f = {}


def msto(cr, x, y, s, mood="happy", flip=False, rot=0.0, look=(-0.45, 0.05)):
    if (mood, look) not in _f:
        _f[mood, look] = F.fox(mood, look)
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(-s if flip else s, s)
    cr.set_source_surface(_f[mood, look], -500, -600); cr.paint(); cr.restore()


def save(s, path, size=None, q=93):
    im = arr(s)[:, :, :3]
    if size:
        im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    if not cv2.imwrite(path, im, [cv2.IMWRITE_JPEG_QUALITY, q] if path.endswith("jpg") else []):
        raise RuntimeError("could not write " + path)
    return im


# band color, its dark end, background light, background dark
THEMES_IQ = [("#FF4D6D", "#E02B50", "#3DB8FF", "#0B62D6"), ("#FF8A1F", "#F06A00", "#A07BFF", "#4B27C9"),
          ("#7A4DF2", "#5B2FD6", "#FFD84D", "#FF9A0D"), ("#12A85A", "#0B8A47", "#FF9AC0", "#E93F86"),
          ("#1F6BFF", "#0F4FD6", "#5FE08A", "#12A85A"), ("#E93F86", "#C92470", "#4FE3D8", "#0E9C9A")]
