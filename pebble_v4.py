"""Animated Pebble v4: cached lifelike body sprite + live eyes, brows, mouth, arms, magnifier.
Same call signature as the older pebble2/pebble3 draw functions (old units: body 180 wide at s=1)."""
import math
import cairocffi as cairo
import pebble4 as P
from realistic import real_eye, hexc
from pebble3 import magnifier

LINER = (0.05, 0.2, 0.18)
LID = ("#9DEBDC", "#4CC2B0")
IRIS = ("#170A03", "#6B3A12", "#E7A23D", "#4A2508")
K = 1.0 / P.S


class PebbleV4:
    def __init__(self):
        self.body = P.pebble(with_arms=False, with_face=False, with_shadow=False)
        self.arm = P.render_arm()

    def _arm(self, cr, x, y, rot, k=1.0):
        cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(K * k, K * k)
        cr.set_source_surface(self.arm, -60, -85); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()

    def hand(self, cr, x, y, s=1.0):
        cr.save(); cr.translate(x, y); cr.scale(s, s); self._arm(cr, 0, 0, math.pi / 2, 0.75); cr.restore()

    def _brows(self, cr, mood):
        shapes = {"idle": (0.0, 0.0), "search": (0.25, -0.2), "surprise": (-0.2, -0.2), "cheer": (-0.1, 0.1), "sad": (-0.35, 0.35), "think": (0.0, -0.3)}
        lift = {"surprise": -8, "cheer": -3}.get(mood, 0)
        a0, a1 = shapes.get(mood, (0, 0))
        cr.set_source_rgba(0.04, 0.3, 0.27, 0.8); cr.set_line_width(2.4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for side, rot in ((-1, a0), (1, a1)):
            cr.save(); cr.translate(side * 32, -44 + lift); cr.rotate(rot * side)
            cr.new_path(); cr.move_to(-9, 1.5); cr.curve_to(-3, -3, 3, -3, 9, 1); cr.stroke(); cr.restore()

    def _mouth(self, cr, mood):
        my = 20
        if mood == "cheer":
            cr.new_path(); cr.move_to(-20, my - 2); cr.curve_to(-17, my + 23, 17, my + 23, 20, my - 2); cr.curve_to(7, my + 1.5, -7, my + 1.5, -20, my - 2); cr.close_path()
            cr.set_source_rgb(*hexc("#3E1015")); cr.fill_preserve(); cr.save(); cr.clip()
            cr.set_source_rgb(*hexc("#D9667A")); cr.save(); cr.translate(0, my + 15); cr.scale(11, 6); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill(); cr.restore()
        elif mood == "surprise":
            cr.save(); cr.translate(0, my + 5); cr.scale(6.5, 8.5); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgb(*hexc("#2E0B10")); cr.fill()
        else:
            cr.set_source_rgba(0.04, 0.24, 0.21, 0.9); cr.set_line_width(2.7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            if mood == "search":
                cr.new_path(); cr.move_to(-8, my + 3); cr.curve_to(-2, my, 5, my, 10, my + 2); cr.stroke()
            elif mood == "sad":
                cr.new_path(); cr.move_to(-11, my + 7); cr.curve_to(-4, my, 4, my, 11, my + 7); cr.stroke()
            else:
                cr.new_path(); cr.move_to(-13, my); cr.curve_to(-5, my + 9, 5, my + 9, 13, my); cr.stroke()

    def draw(self, cr, x, y, s=1.0, t=0.0, mood="idle", look=(0, 0), arms="side", lens=0.0, squash=0.0, wave=0.0, shadow=True, lid=None):
        cr.save(); cr.translate(x, y)
        if shadow:
            g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
            g.add_color_stop_rgba(0, 0.06, 0.12, 0.1, 0.38); g.add_color_stop_rgba(0.6, 0.06, 0.12, 0.1, 0.16); g.add_color_stop_rgba(1, 0.06, 0.12, 0.1, 0)
            cr.save(); cr.translate(5 * s, 82 * s); cr.scale(110 * s, 14 * s); cr.set_source(g); cr.new_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.fill(); cr.restore()
        cr.scale(s * (1 + squash * 0.12), s * (1 - squash * 0.12))
        if arms == "side":
            self._arm(cr, -92, 32, 0.45); self._arm(cr, 92, 32, -0.45)
        elif arms == "up":
            self._arm(cr, -100, -16, -0.95); self._arm(cr, 100, -16, 0.95)
        elif arms == "wave":
            self._arm(cr, -92, 32, 0.45); self._arm(cr, 92, -26 + 8 * math.sin(wave), 0.75 + 0.35 * math.sin(wave))
        cr.save(); cr.scale(K, K); cr.set_source_surface(self.body, -P.OX, -P.OY); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()
        blink = (t % 3.9) < 0.12
        base = {"idle": 0.0, "search": 0.32, "surprise": 0.0, "cheer": 0.0, "sad": 0.22, "think": 0.15}.get(mood, 0.0)
        lid_v = 1.0 if blink else (base if lid is None else lid)
        self._brows(cr, mood)
        for side in (-1, 1):
            ex, ey = side * 32, -14
            so = cairo.RadialGradient(ex, ey + 2, 6, ex, ey + 2, 28)
            so.add_color_stop_rgba(0, 0.0, 0.25, 0.22, 0.22); so.add_color_stop_rgba(1, 0.0, 0.25, 0.22, 0)
            cr.set_source(so); cr.new_path(); cr.arc(ex, ey + 2, 28, 0, 2 * math.pi); cr.fill()
            l = lid_v if not (mood == "search" and side == -1) else (1.0 if blink else 0.0)
            real_eye(cr, ex, ey, 18, 20.7 if mood != "surprise" else 22.7, look, l, iris=IRIS, liner=LINER, lid_col=LID, sclera=True, happy=(mood == "cheer"))
        self._mouth(cr, mood)
        if lens > 0.01:
            k = lens
            lx_, ly_ = -32 + (1 - k) * -40, -14 + (1 - k) * 90
            cr.save(); cr.new_path(); cr.arc(lx_, ly_, 33, 0, 2 * math.pi); cr.clip()
            cr.set_source_rgb(*hexc("#5CCAB8")); cr.paint()
            cr.translate(-32, -14); cr.scale(1.45, 1.45); cr.translate(32, 14)
            real_eye(cr, -32, -14, 18, 20.7, look, 1.0 if blink else 0.0, iris=IRIS, liner=LINER, lid_col=LID, sclera=True)
            cr.restore()
            magnifier(cr, lx_, ly_, 33, lx_ - 34, ly_ + 78)
        cr.restore()


_P = None
def get():
    global _P
    if _P is None:
        _P = PebbleV4()
    return _P
