"""Render the upcoming Shorts for the GitHub Action and write index.json.

  python3 ci_render.py --prev prev --out site [--days-ahead 9] [--keep-days 10]

Episodes released from `keep-days` ago up to `days-ahead` from now are kept in the output folder.
A video already in the previous output (`--prev`) is reused, so each episode is rendered once.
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prev", default="prev")
    ap.add_argument("--out", default="site")
    ap.add_argument("--days-ahead", type=float, default=9)
    ap.add_argument("--keep-days", type=float, default=10)
    a = ap.parse_args()
    cfg = episode.load_config()
    now = dt.datetime.now(dt.timezone.utc)
    os.makedirs(a.out, exist_ok=True)
    index = []
    n = 1
    while True:
        when = episode.release_date(n, cfg)
        if when > now + dt.timedelta(days=a.days_ahead):
            break
        if when >= now - dt.timedelta(days=a.keep_days):
            name = "ep%03d.mp4" % n
            old = os.path.join(a.prev, name)
            if os.path.exists(old):
                shutil.copy(old, os.path.join(a.out, name))
                print("reused", name)
            else:
                final, _ = make_short.build(n, os.path.join(a.out, "_work"))
                shutil.move(final, os.path.join(a.out, name))
                print("rendered", name)
            meta = episode.metadata(n)
            meta.update(video=name, publish_at_utc=when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        bytes=os.path.getsize(os.path.join(a.out, name)))
            index.append(meta)
        n += 1
    shutil.rmtree(os.path.join(a.out, "_work"), ignore_errors=True)
    with open(os.path.join(a.out, "index.json"), "w") as f:
        json.dump(dict(updated_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"), channel_id=cfg.get("youtube_channel_id"),
                       episodes=index), f, ensure_ascii=False, indent=2)
    print(len(index), "episodes in index.json")


if __name__ == "__main__":
    main()
