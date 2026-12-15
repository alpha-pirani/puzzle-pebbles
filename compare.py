import math, random, cairocffi as cairo
from realistic import hexc
import fox as F, pebble4 as P
W, H = 1800, 1100
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#8FD3FF")); g.add_color_stop_rgb(0.55, *hexc("#DDF2FF")); g.add_color_stop_rgb(1, *hexc("#FFF0D2")); cr.set_source(g); cr.paint()
sun = cairo.RadialGradient(1500, 120, 10, 1500, 120, 520)
sun.add_color_stop_rgba(0, 1, 0.97, 0.82, 0.95); sun.add_color_stop_rgba(0.25, 1, 0.93, 0.7, 0.45); sun.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
cr.set_source(sun); cr.paint()
r = random.Random(4)
for i in range(26):
    x, y, rad = r.uniform(0, W), r.uniform(60, 700), r.uniform(18, 70)
    bg = cairo.RadialGradient(x, y, 1, x, y, rad); bg.add_color_stop_rgba(0, 1, 1, 1, 0.35); bg.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(bg); cr.new_path(); cr.arc(x, y, rad, 0, 2 * math.pi); cr.fill()
# far hill
hg = cairo.LinearGradient(0, 640, 0, 900); hg.add_color_stop_rgb(0, *hexc("#B8E6A6")); hg.add_color_stop_rgb(1, *hexc("#8CCB79"))
cr.set_source(hg); cr.new_path(); cr.move_to(0, 760); cr.curve_to(400, 640, 900, 700, 1200, 690); cr.curve_to(1500, 680, 1700, 700, W, 720); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
# near hill
hg = cairo.LinearGradient(0, 800, 0, H); hg.add_color_stop_rgb(0, *hexc("#8EE07A")); hg.add_color_stop_rgb(1, *hexc("#3E9E45"))
cr.set_source(hg); cr.new_path(); cr.move_to(0, 860); cr.curve_to(500, 790, 1300, 790, W, 860); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
for i in range(90):
    fx, fy = r.uniform(0, W), r.uniform(840, H - 10)
    col = r.choice(["#FFFFFF", "#FFE36E", "#FF9EC4", "#FFB86B"])
    k = r.uniform(0.7, 1.3)
    cr.set_source_rgba(*hexc(col), 0.95)
    for j in range(5):
        a = j * 2 * math.pi / 5
        cr.new_path(); cr.arc(fx + 6 * k * math.cos(a), fy + 6 * k * math.sin(a), 4.5 * k, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc("#FFB21F")); cr.new_path(); cr.arc(fx, fy, 3.5 * k, 0, 2 * math.pi); cr.fill()
def place(sprite, x, y, k):
    cr.save(); cr.translate(x, y); cr.scale(k, k); cr.set_source_surface(sprite, -500, -600); cr.paint(); cr.restore()
place(P.pebble("smile", look=(0.1, 0.05)), 470, 610, 0.92)
place(F.fox("smile", look=(-0.1, 0.05)), 1330, 590, 0.94)
def label(txt, x, y, size=60, col="#22303C"):
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(size)
    xb, yb, tw, th, _, _ = cr.text_extents(txt); cr.move_to(x - tw / 2, y); cr.text_path(txt)
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.set_line_join(1); cr.stroke_preserve(); cr.set_source_rgb(*hexc(col)); cr.fill()
label("1. Pebble", 470, 1055)
label("2. Fox cub", 1330, 1055)
s.write_to_png("out/New character options v2.png")
