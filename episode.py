"""Episode plans and YouTube text for "Find the Odd One Out" Shorts.

plan(n)      -> the three levels of episode n (same n always gives the same puzzle)
metadata(n)  -> title, description and tags for episode n
release_date(n, cfg) / episode_for(date, cfg) -> the release schedule
"""
import datetime as dt
import json
import os
import random
from zoneinfo import ZoneInfo

import items

HERE = os.path.dirname(os.path.abspath(__file__))
LEVEL_STYLE = [
    dict(n=3, T=5, label="LEVEL 1", diff="EASY", col="#22C55E", key="easy"),
    dict(n=4, T=6, label="LEVEL 2", diff="MEDIUM", col="#FF9F1C", key="medium"),
    dict(n=5, T=7, label="LEVEL 3", diff="HARD", col="#FF4D6D", key="hard"),
]
PLURAL = dict(balloon="balloons", fish="fish", star="stars", apple="apples", car="cars", ladybug="ladybugs",
              flower="flowers", cupcake="cupcakes", sun="suns", mushroom="mushrooms", icecream="ice creams",
              chick="chicks", umbrella="umbrellas", heart="hearts")
# Episode 1 is the first Short that was made by hand.
FIRST = [("balloon", "color", 5), ("fish", "flip", 9), ("star", "sleepy", 17)]


def load_config():
    with open(os.path.join(HERE, "config.json")) as f:
        return json.load(f)


def _choices(n):
    """Items for episodes 1..n; no item repeats inside an episode or from the episode before."""
    out = [FIRST]
    for e in range(2, n + 1):
        rng = random.Random(7919 * e + 17)
        prev = {k for k, _, _ in out[-1]}
        used, picks = set(), []
        for st in LEVEL_STYLE:
            opts = [k for k in items.ODD if items.ODD[k][st["key"]] and k not in used and k not in prev]
            if not opts:
                opts = [k for k in items.ODD if items.ODD[k][st["key"]] and k not in used]
            k = rng.choice(sorted(opts))
            odd_type = rng.choice(items.ODD[k][st["key"]])
            cells = st["n"] * st["n"]
            pos = rng.randrange(cells)
            if st["n"] == 3 and pos == 4 and rng.random() < 0.6:  # the middle is too easy too often
                pos = rng.choice([0, 1, 2, 3, 5, 6, 7, 8])
            used.add(k)
            picks.append((k, odd_type, pos))
        out.append(picks)
    return out


def plan(n):
    picks = _choices(n)[n - 1]
    levels = []
    for st, (k, odd_type, pos) in zip(LEVEL_STYLE, picks):
        L = {key: st[key] for key in ("n", "T", "label", "diff", "col")}
        L.update(kind=k, odd_type=odd_type, odd=pos, seed=n)
        levels.append(L)
    return levels


TITLES = [
    "Find the Odd One Out! {e} Puzzle #{n} for Kids | Puzzle Pebbles",
    "Can You Spot the Odd One? {e} 3 Levels, Easy to Hard | Puzzle Pebbles #{n}",
    "Odd One Out Challenge {e} Kids Picture Puzzle #{n} | Puzzle Pebbles",
    "Which One Is Different? {e} Odd One Out #{n} | Puzzle Pebbles",
    "Spot It Fast! {e} Odd One Out Puzzle #{n} for Kids | Puzzle Pebbles",
]

CLUES = dict(color="a different color", flip="facing the other way", nofin="missing its top fin",
             upside="upside down", sleepy="sleeping", wink="winking", bite="has a bite", noleaf="no leaf",
             onewindow="only one window", nospots="no spots", spots5="one spot missing",
             center="a brown middle", petal5="only five petals", nocherry="no cherry",
             nosprinkles="no sprinkles", sunglasses="wearing sunglasses", nodots="no dots",
             lessdots="one dot missing", onescoop="only one scoop", nostring="no string",
             hookflip="handle curls the other way")


def metadata(n):
    levels = plan(n)
    emo = "".join(items.NAMES[L["kind"]][1] for L in levels)
    title = TITLES[(n - 1) % len(TITLES)].format(e=emo, n=n)
    lines = [f"Puzzle #{n}: three quick picture puzzles with Pebble! Find the one that is different before the timer runs out.", ""]
    marks = ["🟢", "🟠", "🔴"]
    for i, L in enumerate(levels):
        lines.append(f"{marks[i]} Level {i + 1} ({L['diff'].lower()}): {PLURAL[L['kind']]}")
    lines += ["", "Pause the video if your child needs more time, then count how many you found together.",
              "No reading needed: just look closely and spot it. Made for kids ages 4 to 8.", ""]
    ans = []
    for i, L in enumerate(levels):
        r, c = divmod(L["odd"], L["n"])
        ans.append(f"Level {i + 1}: row {r + 1}, column {c + 1} ({CLUES.get(L['odd_type'], 'different')})")
    lines += ["Answers for grown-ups:"] + ans
    lines += ["", "New puzzles every day on Puzzle Pebbles.", "",
              "#shorts #oddoneout #puzzlesforkids #kidsgames #brainteasers"]
    tags = ["odd one out", "find the odd one out", "spot the odd one out", "puzzles for kids", "kids puzzle",
            "picture puzzle", "visual puzzle", "brain teasers for kids", "preschool games", "kindergarten games",
            "kids games", "puzzle pebbles", "pebble"] + [PLURAL[L["kind"]] + " puzzle" for L in levels]
    return dict(series="odd-one-out", episode=n, title=title[:100], description="\n".join(lines), tags=tags,
                levels=[dict(kind=L["kind"], odd=L["odd_type"], answer=a) for L, a in zip(levels, ans)])


# ---------------------------------------------------------------- schedule
def release_dates(cfg, count, series="odd-one-out"):
    """The first `count` release moments of a series (aware datetimes in UTC).
    A series releases on its weekdays from `from` (or `first_release`), plus any one-off dates in `extra`."""
    sc = cfg["series"][series]
    tz = ZoneInfo(cfg["release_timezone"])
    hh, mm = (int(x) for x in sc.get("release_time", cfg["release_time"]).split(":"))
    day = dt.date.fromisoformat(sc.get("from", sc["first_release"]))
    wanted = {d.lower()[:3] for d in sc["days"]}
    days = {dt.date.fromisoformat(d) for d in sc.get("extra", [])}
    until = dt.date.fromisoformat(sc["until"]) if "until" in sc else None     # last day of a series that has ended
    while len(days) < count and not (until and day > until):
        if day.strftime("%a").lower() in wanted:
            days.add(day)
        day += dt.timedelta(days=1)
    return [dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=tz).astimezone(dt.timezone.utc) for d in sorted(days)][:count]


def release_date(n, cfg, series="odd-one-out"):
    """None when the series has ended before episode n."""
    d = release_dates(cfg, n, series)
    return d[n - 1] if len(d) >= n else None


def next_episode_after(now_utc, cfg, lead_hours=20, series="odd-one-out"):
    """The first episode whose release is at least `lead_hours` after now."""
    n = 1
    while True:
        when = release_date(n, cfg, series)
        if when is None:
            raise ValueError(series + " has ended")
        if when >= now_utc + dt.timedelta(hours=lead_hours):
            return n, when
        n += 1
