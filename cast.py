import math, random, cairocffi as cairo
from pebble3 import pebble, hexc
from friends import dot, rolo
W, H = 1800, 1100
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#BFE4FF")); g.add_color_stop_rgb(0.62, *hexc("#EAF6FF")); g.add_color_stop_rgb(1, *hexc("#FFF2D8")); cr.set_source(g); cr.paint()
# soft clouds
cr.set_source_rgba(1, 1, 1, 0.8)
for cx, cy, k in ((260, 170, 1.0), (1480, 140, 1.2), (900, 110, 0.7)):
    for dx, dy, rr in ((-60, 10, 45), (0, -10, 60), (60, 10, 45), (0, 20, 50)):
        cr.new_path(); cr.arc(cx + dx * k, cy + dy * k, rr * k, 0, 2 * math.pi); cr.fill()
# grass hill
hg = cairo.LinearGradient(0, 760, 0, H); hg.add_color_stop_rgb(0, *hexc("#9BE07F")); hg.add_color_stop_rgb(1, *hexc("#4FAE50"))
cr.set_source(hg); cr.new_path(); cr.move_to(0, 820); cr.curve_to(500, 720, 1300, 720, W, 820); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
r = random.Random(3)
for i in range(60):
    fx, fy = r.uniform(0, W), r.uniform(800, H - 20)
    col = r.choice(["#FFFFFF", "#FFE36E", "#FF9EC4"])
    cr.set_source_rgba(*hexc(col), 0.9)
    for k in range(5):
        a = k * 2 * math.pi / 5
        cr.new_path(); cr.arc(fx + 6 * math.cos(a), fy + 6 * math.sin(a), 4.5, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc("#FFB21F")); cr.new_path(); cr.arc(fx, fy, 3.5, 0, 2 * math.pi); cr.fill()
pebble(cr, 900, 640, 2.4, t=0.6, mood="cheer", arms="up")
dot(cr, 380, 700, 1.9, t=0.6, mood="laugh", look=(0.4, 0.1))
rolo(cr, 1440, 700, 1.75, t=0.6, mood="happy", look=(-0.5, 0.2))
def label(txt, sub, x, y):
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(64)
    xb, yb, tw, th, _, _ = cr.text_extents(txt)
    cr.move_to(x - tw / 2, y); cr.text_path(txt); cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.set_line_join(1); cr.stroke_preserve()
    cr.set_source_rgb(*hexc("#22303C")); cr.fill()
    cr.set_font_size(34); xb, yb, tw, th, _, _ = cr.text_extents(sub)
    cr.move_to(x - tw / 2, y + 48); cr.text_path(sub); cr.set_source_rgb(1, 1, 1); cr.set_line_width(8); cr.stroke_preserve()
    cr.set_source_rgb(*hexc("#22303C")); cr.fill()
label("Dot", "fast and helpful", 380, 905)
label("Pebble", "curious, never gives up", 900, 960)
label("Rolo", "slow, calm and wise", 1440, 905)
cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(76)
t = "Meet the Puzzle Pebbles friends!"
xb, yb, tw, th, _, _ = cr.text_extents(t); cr.move_to(W / 2 - tw / 2, 120); cr.text_path(t)
cr.set_source_rgb(1, 1, 1); cr.set_line_width(14); cr.stroke_preserve(); cr.set_source_rgb(*hexc("#FF4D6D")); cr.fill()
s.write_to_png("out/Puzzle Pebbles - meet the friends.png")
