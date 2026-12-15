import cairocffi as cairo
from realistic import hexc
import fox as F
W, H = 2000, 1000
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc("#CDEBFF")); g.add_color_stop_rgb(1, *hexc("#FFF1D6")); cr.set_source(g); cr.paint()
for i, (m, lk) in enumerate((("smile", (0, 0.05)), ("surprise", (0, 0)), ("happy", (0, 0)), ("think", (0.6, -0.5)))):
    cx = 250 + 500 * i
    cr.save(); cr.translate(cx, 470); cr.scale(0.72, 0.72); cr.set_source_surface(F.fox(m, lk), -500, -600); cr.paint(); cr.restore()
    cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(46); cr.set_source_rgb(*hexc("#22303C"))
    t = {"smile": "smile", "surprise": "surprise", "happy": "laugh", "think": "think"}[m]
    xb, yb, tw, th, _, _ = cr.text_extents(t); cr.move_to(cx - tw / 2, 845); cr.show_text(t)
cr.select_font_face("Fredoka Light", 0, 1); cr.set_font_size(64); cr.set_source_rgb(*hexc("#FF4D6D"))
t = "Msto"; xb, yb, tw, th, _, _ = cr.text_extents(t); cr.move_to(W / 2 - tw / 2, 80); cr.show_text(t)
s.write_to_png("out/Msto expressions.png")
