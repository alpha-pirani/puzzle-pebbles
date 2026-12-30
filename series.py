"""One place that knows every series: how to set it up, its YouTube text and its file names."""
import episode

SERIES = ["choice", "choice-long", "guess", "iq-quiz", "odd-one-out", "count-it", "what-comes-next", "marathon", "playtime"]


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
    if sid == "guess":
        import guess
        guess.setup(n)
        return guess
    if sid == "choice":
        import choice
        choice.setup(n)
        return choice
    if sid == "choice-long":
        import choice_long
        choice_long.setup(n)
        return choice_long
    if sid == "iq-quiz":
        import iq
        iq.setup(n)
        return iq
    import render
    if sid == "odd-one-out":
        render.set_levels(episode.plan(n))
        render.INTRO_LINES = [("FIND THE", 118), ("ODD ONE", 168), ("OUT!", 230)]
        render.OUTRO_LINES = ["How many", "did you find?"]
        render.SKIP_INTRO = True      # the first puzzle is there at once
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
    if sid == "choice":
        import choice
        return choice.metadata(n)
    if sid == "choice-long":
        import choice_long
        return choice_long.metadata(n)
    if sid == "guess":
        import guess
        return guess.metadata(n)
    if sid == "iq-quiz":
        import iq
        return iq.metadata(n)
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
