"""Channel banner 2560x1440 (python3 banner.py -> out/). Everything important sits in the 1546x423 middle strip
that every device shows."""
import math
import os

import cairocffi as cairo

import render as R
from art import WHITE, hexc, msto, pattern, peb, piece, rich, save, sticker, surf

W, H = 2560, 1440


def cloud(cr, x, y, k, alpha=0.95):
    cr.push_group(); cr.set_source_rgb(1, 1, 1)
    for dx, dy, r in ((-120, 10, 62), (-50, -34, 82), (45, -18, 92), (125, 14, 60), (0, 24, 80)):
        cr.arc(x + dx * k, y + dy * k, r * k, 0, 2 * math.pi); cr.fill()
    R.rrect(cr, x - 180 * k, y + 10 * k, 365 * k, 72 * k, 36 * k); cr.fill()
    cr.pop_group_to_source(); cr.paint_with_alpha(alpha)


def logo(cr, cx, cy, k=1.0):
    """PUZZLE PEBBLES on two lines and what the channel is about."""
    rich(cr, [("PUZZLE", "#FFD93B")], cx, cy - 102 * k, 164 * k, rot=-0.03, ow=0.2)
    rich(cr, [("PEBBLES", "#FFFFFF")], cx, cy + 46 * k, 164 * k, rot=0.015, ow=0.2)
    R.rrect(cr, cx - 262 * k, cy + 140 * k, 524 * k, 62 * k, 31 * k); cr.set_source_rgb(*hexc("#FF4D6D")); cr.fill()
    R.text(cr, "Learn and play every day!", cx, cy + 171 * k, 38 * k, WHITE)


def draw():
    """Bright day: a road of puzzle pieces, the name in the middle and a friend on each side."""
    s, cr = surf(W, H)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#19A7FF")); g.add_color_stop_rgb(1, *hexc("#8FE0FF")); cr.set_source(g); cr.paint()
    pattern(cr, W, H, 0.10, 170, 4)
    for x, y, k in ((240, 560, .9), (2330, 600, 1.0), (2100, 260, .8), (560, 250, .9), (1350, 330, .8), (60, 250, .7)):
        cloud(cr, x, y, k, 0.9)
    cols = [("#FF6B81", "#F0405C"), ("#FFD93B", "#FFB400"), ("#5BD66F", "#2FAE57"), ("#A98BFF", "#7450E8"), ("#FFA63D", "#FF7F11")]
    n = 12; w = W / n
    for row in (2, 1, 0):
        for i in range(n, -2, -1):
            c0, c1 = cols[(i + row * 2) % 5]
            piece(cr, i * w + w / 3, 900 + row * w, w, w, c0, c1, (0 if row == 0 else -1, -1, 1, 1))
    sticker(cr, W, H, lambda c: (msto(c, 1865, 775, 0.425, "happy"), peb(c, 715, 795, 1.32, "idle", "wave", (0.5, -0.1), 1.0)), 14)
    logo(cr, 1280, 700)
    return s


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    save(draw(), "out/Puzzle Pebbles - channel banner.jpg", q=95)
