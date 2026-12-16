"""Channel banner 2560x1440. Everything important sits in the 1546x423 middle strip that every device shows."""
import math, random, cairocffi as cairo
import items, fox as F
from realistic import hexc
from pebble_v4 import get
W, H = 2560, 1440
SX0, SY0, SW, SH = 507, 508, 1546, 423   # safe area
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, *hexc("#AEE0FF")); g.add_color_stop_rgb(0.55, *hexc("#DDF1FF")); g.add_color_stop_rgb(1, *hexc("#FFF0CF"))
cr.set_source(g); cr.paint()
cr.set_source_rgba(1, 1, 1, 0.4)
for yy in range(0, H + 90, 90):
    for xx in range(0, W + 90, 90):
        cr.arc(xx + (45 if (yy // 90) % 2 else 0), yy, 8, 0, 2 * math.pi); cr.fill()
# soft clouds of light behind the middle
for cx, cy, r in ((1280, 720, 760), (600, 760, 380), (1960, 740, 400)):
    rg = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    rg.add_color_stop_rgba(0, 1, 1, 1, 0.75); rg.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(rg); cr.paint()
# scattered puzzle items, kept clear of the title and the two characters
rng = random.Random(5)
kinds = ["balloon", "star", "apple", "fish", "flower", "cupcake", "heart", "chick", "mushroom", "icecream", "ladybug", "sun", "car", "umbrella"]
spots = []
def free(x, y, r):
    if 860 < x < 1800 and 560 < y < 900: return False      # title
    if 470 < x < 900 and 480 < y < 960: return False        # Pebble
    if 1680 < x < 2120 and 480 < y < 960: return False      # Msto
    return all(math.hypot(x - a, y - b) > r + c + 30 for a, b, c in spots)
tries = 0
while len(spots) < 34 and tries < 5000:
    tries += 1
    x, y = rng.uniform(60, W - 60), rng.uniform(60, H - 60)
    r = rng.uniform(55, 95)
    if free(x, y, r):
        spots.append((x, y, r))
for i, (x, y, r) in enumerate(spots):
    cr.save(); cr.translate(x, y); cr.rotate(rng.uniform(-0.35, 0.35))
    cr.push_group(); items.draw(kinds[i % len(kinds)], cr, r * 2.1); cr.pop_group_to_source(); cr.paint_with_alpha(0.55)
    cr.restore()
# Pebble (left) and Msto (right)
P = get()
P.draw(cr, 690, 755, 1.28, t=0.6, mood="cheer", arms="up")
cr.save(); cr.translate(1880, 742); cr.scale(0.30, 0.30); cr.set_source_surface(F.fox("smile", (-0.45, 0.05)), -500, -600); cr.paint(); cr.restore()
def text(t, x, y, size, fill, outline=None, ow=0, rot=0.0):
    cr.save(); cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(size)
    xb, yb, tw, th, _, _ = cr.text_extents(t)
    cr.translate(x, y); cr.rotate(rot); cr.move_to(-xb - tw / 2, -yb - th / 2); cr.text_path(t)
    if outline:
        cr.set_source_rgb(*outline); cr.set_line_width(ow); cr.set_line_join(1); cr.stroke_preserve()
    cr.set_source_rgb(*fill); cr.fill(); cr.restore()
    return tw
NAVY = hexc("#22303C")
def width(t, size):
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(size); return cr.text_extents(t)[2]
TS, GAP, CX = 122, 34, 1290
w1, w2 = width("Puzzle", TS), width("Pebbles", TS)
x0 = CX - (w1 + GAP + w2) / 2
text("Puzzle", x0 + w1 / 2, 672, TS, hexc("#FF9A2E"), NAVY, 18, -0.03)
text("Pebbles", x0 + w1 + GAP + w2 / 2, 680, TS, hexc("#FF4D6D"), NAVY, 18, 0.03)
# pill with the tagline
def rrect(x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); cr.close_path()
cr.set_source_rgb(*NAVY); rrect(CX - 440, 782, 880, 90, 45); cr.fill()
text("Daily puzzles  •  Wed Playtime  •  Sat Marathon", CX, 827, 39, (1, 1, 1))
s.write_to_png("out/Puzzle Pebbles - channel banner.png")
# previews: what desktop and phones show
import cv2
im = cv2.imread("out/Puzzle Pebbles - channel banner.png")
cv2.imwrite("chk/banner_full.jpg", cv2.resize(im, (1280, 720)))
cv2.imwrite("chk/banner_desktop.jpg", cv2.resize(im[SY0:SY0 + SH, :], (1280, 212)))
cv2.imwrite("chk/banner_phone.jpg", im[SY0:SY0 + SH, SX0:SX0 + SW])
