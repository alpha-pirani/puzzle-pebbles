import math, random, cairocffi as cairo
from pebble3 import hexc
from pebble_v4 import get
pebble = get().draw
S = 800
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); cr = cairo.Context(s)
g = cairo.RadialGradient(400, 330, 40, 400, 400, 560)
g.add_color_stop_rgb(0, *hexc("#FFF4C2")); g.add_color_stop_rgb(0.55, *hexc("#FFD45C")); g.add_color_stop_rgb(1, *hexc("#FFB21F"))
cr.set_source(g); cr.paint()
cr.set_source_rgba(1, 1, 1, 0.28)
for yy in range(0, S + 60, 60):
    for xx in range(0, S + 60, 60):
        cr.new_sub_path(); cr.arc(xx + (30 if (yy // 60) % 2 else 0), yy, 6, 0, 2 * math.pi); cr.fill()
# little sparkles
def spark(x, y, r):
    cr.save(); cr.translate(x, y); cr.move_to(0, -r)
    for k in range(4):
        a = k * math.pi / 2
        cr.curve_to(r * 0.12 * math.cos(a + 0.8), r * 0.12 * math.sin(a + 0.8) - 0, 0, 0, r * math.cos(a + math.pi / 2), r * math.sin(a + math.pi / 2))
    cr.close_path(); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill(); cr.restore()
spark(170, 230, 34); spark(640, 210, 24); spark(660, 560, 30)
pebble(cr, 400, 470, 2.7, t=0.5, mood="idle", look=(0.15, 0.1), arms="side", lens=1.0)
s.write_to_png("out/Puzzle Pebbles - profile picture.png")
