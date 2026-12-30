# Puzzle Pebbles production kit

Code that draws the Puzzle Pebbles motion Shorts and makes their sound effects (no music, no voice).

- `pebble3.py`: Pebble, the mascot, in the soft 3D look: six expressions (idle, search, surprise, cheer, sad, think), arms, magnifying glass. `pebble2.py` is the older flat look.
- `friends.py`: Dot the ladybug and Rolo the snail, Pebble's friends, same style. `cast.py` and `friends_sheet.py` draw their pictures.
- `avatar.py` / `sheet.py`: channel profile picture and character sheet. `banner.py`: the 2560x1440 channel banner.
- `render.py`: the scenes (intro, 3 levels, outro), the Pebble mascot, puzzle items, timer and confetti. 1080x1920, 30 fps.
- `sfx.py`: sound effects synthesized from scratch (pop, tick, whoosh, ding, sparkle, boing, thump) and Pebble's own sounds: sonic-logo chirp, curious hmm, gasp, yay, giggle.
- `build.py`: makes the sound mix, renders each scene, joins them and adds the sound -> `out/final.mp4`.
- `fonts/`: Fredoka (SIL Open Font License). Install it so the system can find the family "Fredoka Light" in bold weight.

Needs: Python 3, `pip install cairocffi numpy scipy`, and ffmpeg.
Run: `python3 build.py` (edit the output folder at the top of build.py first).
Stills for checking: `python3 render.py still stills 1.6 9.4 25.6`.

## Daily Shorts (automatic)

- `items.py`: 14 puzzle items drawn in code (balloon, fish, star, apple, car, ladybug, flower, cupcake, sun, mushroom,
  ice cream, chick, umbrella, heart), each with odd versions sorted easy / medium / hard.
- `episode.py`: picks the three levels of every episode (same number, same puzzle; no item repeats from the episode
  before), writes the YouTube title, description and tags, and works out the release dates.
- `patterns.py`: the What Comes Next? Shorts. `playtime.py`: the Wednesday Pebble and Msto Playtime (1920x1080, learning games, no dancing).
- `count.py`: the Count It! Shorts. `marathon.py`: the weekly Puzzle Marathon (1920x1080, about 7 minutes).
- `art.py`: the shared look of the channel art (sticker rims, puzzle pieces, glow backgrounds, two-color headlines).
- `thumbnail.py`: the custom thumbnails of the two long series, one short question each, a different one every week
  (`python3 thumbnail.py marathon 1 out.jpg`; `python3 thumbnail.py check 60` compares 60 weeks).
- `series.py`: one entry point for all series. `make_short.py`: renders one episode:
  `python3 make_short.py --series count-it --episode 7` (or `--next`; `--stills` for check images).
- `config.json`: release days, time and time zone. `published.json`: episodes already sent to YouTube.
- `setup.sh`: one-time setup on a new machine. `ci_render.py` + `.github/workflows/render.yml`: the GitHub Action that renders upcoming Shorts. `AUTOMATION.md`: how the automatic uploads work.

## Current characters (lifelike look)

- `pebble4.py` + `pebble_v4.py`: Pebble, the main character: a polished jade-stone creature with a seedling and a small pink flower. `pebble_v4.get().draw(...)` animates it (cached body sprite, live eyes, brows, mouth, arms, magnifier). Six expressions: idle, search, surprise, cheer, sad, think.
- `fox.py`: Msto, the fox cub with a teal and yellow scarf, Pebble's friend in Pebble's Playtime. Expressions: smile, surprise, happy, think.
- `realistic.py`: shared helpers for the lifelike look (fur strokes, noise texture, ambient occlusion, realistic eyes).
- `sheet4.py`, `msto_sheet.py`, `duo.py`: draw the expression sheets and the Pebble & Msto picture. Needs opencv-python-headless too.
- Older looks kept for reference: `pebble2.py` (flat), `pebble3.py` (soft 3D), `friends.py` (Dot and Rolo, to be restyled).

## Since January 2027 (formats that grow in this niche)

- `guess.py`: Guess the...! Shorts, four a week. 15 topics, three ways to hide the picture (shadow, close-up, tiles). No intro.
- `iq.py`: Kids IQ Quiz, the Saturday long video. 60 picture questions of eight kinds, easy to hard, about 11 minutes.
- `pics.py`: about 200 pictures from Microsoft Fluent Emoji (MIT license, https://github.com/microsoft/fluentui-emoji),
  downloaded from npm by `setup.sh` into `pics/`.
- `count-it`, `what-comes-next` and `marathon` ended on 2026-12-31 (`until` in config.json).
- `choice.py` + `stories.py`: What Should Pebble Do? Shorts (Tuesday, Saturday). 24 small moments about kindness, good habits and
  safety. To add one, write it as data in `stories.py` and put its name in KIND, HABIT or THIRD and in WORDS.
- `choice_long.py`: the same 24 moments in one 16:9 video.
