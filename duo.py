import math, random, cairocffi as cairo
from realistic import hexc
import fox as F
from pebble_v4 import get
P = get()
exec(open('compare.py').read().split("def place")[0].split("s = cairo.ImageSurface")[0])
W, H = 1800, 1100
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
src = open('compare.py').read()
bg_code = src.split("s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)\n")[1].split("def place")[0]
exec(bg_code)
P = get()
P.draw(cr, 640, 640, 2.6, t=0.6, mood="cheer", arms="up")
cr.save(); cr.translate(1210, 600); cr.scale(0.92, 0.92); cr.set_source_surface(F.fox("smile", (-0.4, 0.05)), -500, -600); cr.paint(); cr.restore()
def label(txt, x, y, size=60, col="#22303C"):
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(size)
    xb, yb, tw, th, _, _ = cr.text_extents(txt); cr.move_to(x - tw / 2, y); cr.text_path(txt)
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(12); cr.set_line_join(1); cr.stroke_preserve(); cr.set_source_rgb(*hexc(col)); cr.fill()
label("Pebble", 640, 1040)
label("Msto", 1210, 1040)
label("Pebble & Msto", 900, 120, 84, "#FF4D6D")
s.write_to_png("out/Pebble and Msto.png")
