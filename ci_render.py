"""Render the upcoming videos of every series for the GitHub Action and write index.json.

  python3 ci_render.py --prev prev --out site [--days-ahead 8] [--keep-days 7]

Episodes released from `keep-days` ago up to `days-ahead` from now are kept in the output folder.
A video already in the previous output (`--prev`) is reused, so each episode is rendered once.
To make a series again after its scenes change, raise its `rev` in config.json.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import episode  # noqa: E402
import make_short  # noqa: E402
import series  # noqa: E402
import thumbnail  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prev", default="prev")
    ap.add_argument("--out", default="site")
    ap.add_argument("--days-ahead", type=float, default=8)
    ap.add_argument("--keep-days", type=float, default=7)
    a = ap.parse_args()
    cfg = episode.load_config()
    now = dt.datetime.now(dt.timezone.utc)
    os.makedirs(a.out, exist_ok=True)
    workers = max(2, os.cpu_count() or 2)
    index, failed = [], []
    try:
        with open(os.path.join(a.prev, "index.json")) as f:
            made = {e["video"]: e.get("rev", 1) for e in json.load(f)["episodes"]}
    except (OSError, ValueError, KeyError):
        made = {}
    for sid in cfg["series"]:
        n, rev = 1, cfg["series"][sid].get("rev", 1)
        while True:
            when = episode.release_date(n, cfg, sid)
            if when is None or when > now + dt.timedelta(days=a.days_ahead):
                break
            if when >= now - dt.timedelta(days=a.keep_days):
                name = series.stem(sid, n) + ".mp4"
                old = os.path.join(a.prev, name)
                if os.path.exists(old) and (made.get(name, 1) == rev or when < now):   # a released video never changes
                    shutil.copy(old, os.path.join(a.out, name))
                    print("reused", name, flush=True)
                else:
                    try:
                        make_short.build(sid, n, a.out, workers)
                    except Exception as err:   # one broken episode must never stop the others
                        failed.append(name)
                        print("FAILED", name, repr(err), flush=True)
                        n += 1
                        continue
                    print("rendered", name, flush=True)
                meta = series.metadata(sid, n)
                meta.update(video=name, publish_at_utc=when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                            rev=rev, format=cfg["series"][sid]["format"], bytes=os.path.getsize(os.path.join(a.out, name)))
                if sid in thumbnail.SERIES:   # long videos get their own thumbnail
                    jpg = series.stem(sid, n) + ".jpg"
                    try:
                        thumbnail.build(sid, n, os.path.join(a.out, jpg))
                        meta["thumbnail"] = jpg
                    except Exception as err:   # a thumbnail problem must never stop the videos
                        print("no thumbnail for", name, repr(err), flush=True)
                index.append(meta)
            n += 1
    index.sort(key=lambda m: m["publish_at_utc"])
    if not index:
        sys.exit("nothing could be rendered")
    with open(os.path.join(a.out, "index.json"), "w") as f:
        json.dump(dict(updated_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"), channel_id=cfg.get("youtube_channel_id"),
                       category_id=cfg.get("youtube_category_id"), privacy=cfg.get("privacy"), episodes=index),
                  f, ensure_ascii=False, indent=2)
    print(len(index), "episodes in index.json;", "failed: " + ", ".join(failed) if failed else "none failed")


if __name__ == "__main__":
    main()
