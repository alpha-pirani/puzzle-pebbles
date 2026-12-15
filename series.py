"""One place that knows every series: how to set it up, its YouTube text and its file names."""
import episode

SERIES = ["odd-one-out", "count-it", "what-comes-next", "marathon", "playtime"]


def setup(sid, n):
    """Configure the renderer for episode n of a series and return the module that has build_scenes()."""
    if sid == "marathon":
        import marathon
        marathon.setup(n)
        return marathon
    if sid == "playtime":
        import playtime
        playtime.setup(n)
        return playtime
    import render
    if sid == "odd-one-out":
        render.set_levels(episode.plan(n))
        render.INTRO_LINES = [("FIND THE", 118), ("ODD ONE", 168), ("OUT!", 230)]
        render.OUTRO_LINES = ["How many", "did you find?"]
    elif sid == "count-it":
        import count
        render.set_levels(count.plan(n))
        render.INTRO_LINES = count.INTRO
        render.OUTRO_LINES = count.OUTRO
    elif sid == "what-comes-next":
        import patterns
        render.set_levels(patterns.plan(n))
        render.INTRO_LINES = patterns.INTRO
        render.OUTRO_LINES = patterns.OUTRO
    else:
        raise ValueError(sid)
    return render


def metadata(sid, n):
    if sid == "odd-one-out":
        return episode.metadata(n)
    if sid == "count-it":
        import count
        return count.metadata(n)
    if sid == "what-comes-next":
        import patterns
        return patterns.metadata(n)
    if sid == "playtime":
        import playtime
        return playtime.metadata(n)
    import marathon
    return marathon.metadata(n)


def stem(sid, n):
    return "%s-%03d" % (sid, n)
