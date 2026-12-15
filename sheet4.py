import cairocffi as cairo
from realistic import hexc
from pebble_v4 import get
P = get()
W, H = 2100, 1180
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#CDEBFF")); g.add_color_stop_rgb(1, *hexc("#FFF1D6")); cr.set_source(g); cr.paint()
poses = [("idle", dict(mood="idle", arms="wave", wave=0.8)), ("search", dict(mood="search", arms="none", lens=1.0, look=(0.6, 0.3))),
         ("surprise", dict(mood="surprise", arms="side", look=(0, 0.1))), ("cheer", dict(mood="cheer", arms="up")),
         ("sad", dict(mood="sad", arms="side", look=(0, 0.5))), ("think", dict(mood="think", arms="side", look=(0.6, -0.6)))]
for i, (name, kw) in enumerate(poses):
    cx = 350 + 700 * (i % 3); cy = 300 + 560 * (i // 3)
    P.draw(cr, cx, cy, 2.0, t=0.5, **kw)
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(44); cr.set_source_rgb(0.13, 0.19, 0.24)
    xb, yb, tw, th, _, _ = cr.text_extents(name); cr.move_to(cx - tw / 2, cy + 250); cr.show_text(name)
s.write_to_png("out/Pebble expressions.png")
