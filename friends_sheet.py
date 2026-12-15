import cairocffi as cairo
from pebble3 import hexc
from friends import dot, rolo
W, H = 1800, 1000
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#CDEBFF")); g.add_color_stop_rgb(1, *hexc("#FFF1D6")); cr.set_source(g); cr.paint()
def lab(t, x, y, size=40):
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(size); cr.set_source_rgb(*hexc("#22303C"))
    xb, yb, tw, th, _, _ = cr.text_extents(t); cr.move_to(x - tw / 2, y); cr.show_text(t)
for i, m in enumerate(("happy", "surprise", "laugh")):
    dot(cr, 300 + 600 * i, 230, 1.7, t=0.6, mood=m, look=(0, 0.1))
    lab("Dot: " + m, 300 + 600 * i, 420)
for i, m in enumerate(("happy", "surprise", "sleepy")):
    rolo(cr, 320 + 600 * i, 690, 1.45, t=0.6, mood=m, look=(-0.3, 0.1))
    lab("Rolo: " + m, 300 + 600 * i, 930)
s.write_to_png("out/Dot and Rolo character sheet.png")
