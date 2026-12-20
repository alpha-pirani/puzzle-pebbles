"""Render one episode of any series and write its YouTube text.

  python3 make_short.py --series count-it --episode 4
  python3 make_short.py --series odd-one-out --next
  options: --out DIR (default ./out/episodes), --stills (check images only, no video)

Writes DIR/<series>-NNN.mp4 and DIR/<series>-NNN.json.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import episode  # noqa: E402
import series  # noqa: E402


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
    for name in ("pebble_logo", "pebble_bip", "pebble_hmm", "pebble_gasp", "pebble_yay", "pebble_giggle",
                 "msto_yip", "msto_bip", "msto_logo", "msto_hmm", "msto_gasp", "msto_yay", "msto_giggle"):
        S[name] = getattr(sfx, name)()
    for k in range(6):
        S["pop%d" % k] = sfx.pop(480 + 70 * k, 0.11)
    for k in range(12):  # counting: each number a little higher
        S["cnt%d" % k] = sfx.pop(560 * (2 ** (k / 12 * 1.6)), 0.13)
    return S


def _render_one(args):
    sid, n, idx, outdir = args
    mod = series.setup(sid, n)
    scenes = mod.build_scenes()
    start = sum(d for _, d, _ in scenes[:idx])
    name, dur, fn = scenes[idx]
    mod.render_scene(name, dur, fn, start, outdir)
    return name


def build(sid, n, outdir, workers=2):
    import sfx
    from scipy.io import wavfile
    mod = series.setup(sid, n)
    work = os.path.join(outdir, "_work_%s_%03d" % (sid, n))
    os.makedirs(work, exist_ok=True)
    scenes = mod.build_scenes()
    events, total = mod.register_all(scenes)
    S = sounds()
    # Msto is a quiet sidekick: only the key moments (intro/outro, big reveal, cheer), and softer than Pebble
    keep = ("msto_logo", "msto_gasp", "msto_yay")
    events = [(t, nm, g * (0.5 if nm.startswith("msto_") else 1.0), p) for t, nm, g, p in events
              if not nm.startswith("msto_") or nm in keep or (nm == "msto_yip" and g >= 0.9)]
    mix = sfx.mix([(t, S[nm], g, max(-1, min(1, p))) for t, nm, g, p in events], total)
    wavfile.write(os.path.join(work, "sfx.wav"), sfx.SR, mix)
    with ProcessPoolExecutor(workers) as ex:
        list(ex.map(_render_one, [(sid, n, i, work) for i in range(len(scenes))]))
    with open(os.path.join(work, "list.txt"), "w") as f:
        for name, _, _ in scenes:
            f.write("file '%s.mp4'\n" % name)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"),
                    "-c", "copy", os.path.join(work, "video_only.mp4")], check=True)
    final = os.path.join(outdir, series.stem(sid, n) + ".mp4")
    tmp = final[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(work, "video_only.mp4"), "-i", os.path.join(work, "sfx.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, final)
    shutil.rmtree(work, ignore_errors=True)
    return final, total


def stills(sid, n, outdir):
    mod = series.setup(sid, n)
    scenes = mod.build_scenes()
    start, paths = 0.0, []
    for name, dur, fn in scenes:
        if name.startswith("level") and int(name[5:]) <= 3:
            for tt, tag in ((min(dur - 3.4, 4.0), "search"), (dur - 1.0, "answer")):
                p = os.path.join(outdir, "%s-check_%s_%s.png" % (series.stem(sid, n), name, tag))
                mod.still(start + tt, p); paths.append(p)
        start += dur
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", default="odd-one-out", choices=series.SERIES)
    ap.add_argument("--episode", type=int)
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "out", "episodes"))
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()
    cfg = episode.load_config()
    if a.next:
        n, when = episode.next_episode_after(dt.datetime.now(dt.timezone.utc), cfg, 20, a.series)
    else:
        n = a.episode
        when = episode.release_date(n, cfg, a.series)
    os.makedirs(a.out, exist_ok=True)
    meta = series.metadata(a.series, n)
    meta["publish_at_utc"] = when.strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.stills:
        meta["check_images"] = stills(a.series, n, a.out)
    else:
        final, total = build(a.series, n, a.out)
        meta["video"] = os.path.basename(final)
        meta["seconds"] = round(total, 2)
    with open(os.path.join(a.out, series.stem(a.series, n) + ".json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in meta.items() if k != "description"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
