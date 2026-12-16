"""Channel profile picture 800x800 (python3 avatar.py -> out/): Pebble and Msto together. YouTube shows it in a circle."""
import os

from art import glow, msto, pattern, peb, save, sticker, surf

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


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    save(draw(), "out/Puzzle Pebbles - profile picture.png")
