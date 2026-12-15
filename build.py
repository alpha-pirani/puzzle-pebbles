import os, subprocess, sys
from scipy.io import wavfile
import render, sfx

OUT = "/home/claude/video/out"
os.makedirs(OUT, exist_ok=True)

SOUNDS = {
    "pop": sfx.pop(520), "pop2": sfx.pop(640), "pop3": sfx.pop(760), "pop_big": sfx.pop(380, 0.2),
    "whoosh": sfx.whoosh(0.45, True), "whoosh_out": sfx.whoosh(0.4, False),
    "boing": sfx.boing(), "thump": sfx.thump(),
    "tick": sfx.tick(1900), "tick_hi": sfx.tick(2500),
    "ding": sfx.ding(1046.5), "ding2": sfx.ding(1318.5),
    "sparkle": sfx.sparkle(seed=3), "sparkle2": sfx.sparkle(1.0, 22, seed=9),
}
for name in ("pebble_logo", "pebble_bip", "pebble_hmm", "pebble_gasp", "pebble_yay", "pebble_giggle"):
    SOUNDS[name] = getattr(sfx, name)()
for k in range(6):  # rising pops for items appearing
    SOUNDS["pop%d" % k] = sfx.pop(480 + 70 * k, 0.11)

scenes = render.build_scenes()
events, total = render.register_all(scenes)
mix = sfx.mix([(t, SOUNDS[n], g, max(-1, min(1, p))) for t, n, g, p in events], total)
wavfile.write(os.path.join(OUT, "sfx.wav"), sfx.SR, mix)
print("audio events:", len(events), "total", round(total, 2))

if "audio" in sys.argv:
    sys.exit()
start = 0.0
for name, dur, fn in scenes:
    render.render_scene(name, dur, fn, start, OUT)
    print("rendered", name)
    start += dur
with open(os.path.join(OUT, "list.txt"), "w") as f:
    for name, _, _ in scenes:
        f.write("file '%s.mp4'\n" % name)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"),
                "-c", "copy", os.path.join(OUT, "video_only.mp4")], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "video_only.mp4"), "-i", os.path.join(OUT, "sfx.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                os.path.join(OUT, "final.mp4")], check=True)
print("done")
