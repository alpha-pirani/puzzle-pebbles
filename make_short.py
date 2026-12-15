"""Render one "Find the Odd One Out" Short and write its YouTube text.

  python3 make_short.py --episode 7            # episode 7
  python3 make_short.py --next                 # the next episode that is due (from config.json)
  options: --out DIR (default ./out/episodes), --stills (only a few check images, no video)

Writes DIR/epNNN/Puzzle-Pebbles-Odd-One-Out-NNN.mp4 and DIR/epNNN/meta.json.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import episode  # noqa: E402


def sounds():
    import sfx
    S = {
        "pop": sfx.pop(520), "pop2": sfx.pop(640), "pop3": sfx.pop(760), "pop_big": sfx.pop(380, 0.2),
        "whoosh": sfx.whoosh(0.45, True), "whoosh_out": sfx.whoosh(0.4, False),
        "boing": sfx.boing(), "thump": sfx.thump(),
        "tick": sfx.tick(1900), "tick_hi": sfx.tick(2500),
        "ding": sfx.ding(1046.5), "ding2": sfx.ding(1318.5),
        "sparkle": sfx.sparkle(seed=3), "sparkle2": sfx.sparkle(1.0, 22, seed=9),
    }
    for name in ("pebble_logo", "pebble_bip", "pebble_hmm", "pebble_gasp", "pebble_yay", "pebble_giggle"):
        S[name] = getattr(sfx, name)()
    for k in range(6):
        S["pop%d" % k] = sfx.pop(480 + 70 * k, 0.11)
    return S


def _render_one(args):
    n, idx, outdir = args
    import render
    render.set_levels(episode.plan(n))
    scenes = render.build_scenes()
    start = sum(d for _, d, _ in scenes[:idx])
    name, dur, fn = scenes[idx]
    render.render_scene(name, dur, fn, start, outdir)
    return name


def build(n, outroot, workers=2):
    import render
    import sfx
    from scipy.io import wavfile
    render.set_levels(episode.plan(n))
    d = os.path.join(outroot, "ep%03d" % n)
    os.makedirs(d, exist_ok=True)
    scenes = render.build_scenes()
    events, total = render.register_all(scenes)
    S = sounds()
    mix = sfx.mix([(t, S[nm], g, max(-1, min(1, p))) for t, nm, g, p in events], total)
    wavfile.write(os.path.join(d, "sfx.wav"), sfx.SR, mix)
    with ProcessPoolExecutor(workers) as ex:
        list(ex.map(_render_one, [(n, i, d) for i in range(len(scenes))]))
    with open(os.path.join(d, "list.txt"), "w") as f:
        for name, _, _ in scenes:
            f.write("file '%s.mp4'\n" % name)
    final = os.path.join(d, "Puzzle-Pebbles-Odd-One-Out-%03d.mp4" % n)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(d, "list.txt"),
                    "-c", "copy", os.path.join(d, "video_only.mp4")], check=True)
    tmp = final[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(d, "video_only.mp4"), "-i", os.path.join(d, "sfx.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, final)
    for name, _, _ in scenes:  # keep only the finished file
        os.remove(os.path.join(d, name + ".mp4"))
    for f_ in ("video_only.mp4", "list.txt", "sfx.wav"):
        os.remove(os.path.join(d, f_))
    return final, total


def stills(n, outroot):
    import render
    render.set_levels(episode.plan(n))
    d = os.path.join(outroot, "ep%03d" % n)
    os.makedirs(d, exist_ok=True)
    scenes = render.build_scenes()
    start, paths = 0.0, []
    for name, dur, fn in scenes:
        if name.startswith("level"):
            for tt, tag in ((dur - 3.4, "search"), (dur - 1.6, "found")):
                p = os.path.join(d, "check_%s_%s.png" % (name, tag))
                render.still(start + tt, p); paths.append(p)
        start += dur
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int)
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "out", "episodes"))
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()
    cfg = episode.load_config()
    if a.next:
        n, when = episode.next_episode_after(dt.datetime.now(dt.timezone.utc), cfg, cfg["review_hours_before_release"])
    else:
        n = a.episode
        when = episode.release_date(n, cfg)
    meta = episode.metadata(n)
    meta["publish_at_utc"] = when.strftime("%Y-%m-%dT%H:%M:%SZ")
    d = os.path.join(a.out, "ep%03d" % n)
    os.makedirs(d, exist_ok=True)
    if a.stills:
        meta["check_images"] = stills(n, a.out)
    else:
        final, total = build(n, a.out)
        meta["video"] = final
        meta["seconds"] = round(total, 2)
    with open(os.path.join(d, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
