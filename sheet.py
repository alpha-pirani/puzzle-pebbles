import math, sys, cairocffi as cairo
from pebble2 import pebble, hexc
W,H=1800,560
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); cr=cairo.Context(s)
g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*hexc("#BFE6FF")); g.add_color_stop_rgb(1,*hexc("#FFF3D6")); cr.set_source(g); cr.paint()
poses=[("idle",dict(mood="idle",arms="wave",wave=0.8)),("search",dict(mood="search",arms="none",lens=1.0,look=(0.6,0.2))),
       ("surprise",dict(mood="surprise",arms="side",look=(0,0.2))),("cheer",dict(mood="cheer",arms="up"))]
for i,(name,kw) in enumerate(poses):
    pebble(cr,225+450*i,270,1.6,t=0.5,**kw)
    cr.select_font_face("Fredoka Light",0,1); cr.set_font_size(40); cr.set_source_rgb(0.13,0.19,0.24)
    xb,yb,tw,th,_,_=cr.text_extents(name); cr.move_to(225+450*i-tw/2,520); cr.show_text(name)
s.write_to_png("stills/pebble_sheet.png")
