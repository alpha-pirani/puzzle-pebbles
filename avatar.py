"""Channel profile picture 800x800 (python3 avatar.py -> out/): Pebble and Msto together. YouTube shows it in a circle.
It also writes watermark.png, the same picture as a small round badge that render.watermark() puts on every video."""
import math
import os

import cv2
import numpy as np

from art import arr, glow, msto, pattern, peb, save, sticker, surf

S = 800


def draw():
    s, cr = surf(S, S)
    glow(cr, S, S, "#FFE97A", "#FFAE00", 400, 380, 470)
    pattern(cr, S, S, 0.16, 130, 9)

    def friends(c):
        msto(c, 505, 430, 0.74, "happy", False, 0.04)
        peb(c, 290, 520, 1.95, "idle", "up", (0.25, -0.05), 0.0, -0.06)
    sticker(cr, S, S, friends, 14)
    return s


def badge(size=240):
    """The picture in a circle with a white ring, on a transparent background."""
    s, cr = surf(S, S)
    cr.arc(400, 400, 398, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.arc(400, 400, 366, 0, 2 * math.pi); cr.clip()
    cr.set_source_surface(draw()); cr.paint()
    a = cv2.resize(arr(s), (size, size), interpolation=cv2.INTER_AREA).astype(np.float32)
    k = np.maximum(a[:, :, 3:], 1) / 255                         # cairo keeps colors multiplied by alpha, PNG does not
    a[:, :, :3] = np.clip(a[:, :, :3] / k, 0, 255)
    return a.round().astype(np.uint8)


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    save(draw(), "out/Puzzle Pebbles - profile picture.png")
    cv2.imwrite("watermark.png", badge())
