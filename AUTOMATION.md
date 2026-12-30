# Puzzle Pebbles: automatic uploads

Two parts work together. Nobody has to do anything by hand.

## 1. GitHub makes the videos (`.github/workflows/render.yml`)

Every day at 05:17 UTC a GitHub Action runs `ci_render.py`. It renders every video released in the next
8 days (each one only once), and saves them on the `videos` branch with `index.json` (series, title,
description, tags, release time for each episode). Public links:

- `https://raw.githubusercontent.com/alpha-pirani/puzzle-pebbles/videos/index.json`
- `https://raw.githubusercontent.com/alpha-pirani/puzzle-pebbles/videos/<series>-NNN.mp4`
- `https://raw.githubusercontent.com/alpha-pirani/puzzle-pebbles/videos/<series>-NNN.jpg` (thumbnail, long videos only;
  its name is in the `thumbnail` field of the episode)

It can also be started by hand: Actions > Render upcoming Shorts > Run workflow.

## 2. Claude puts them on YouTube (a daily scheduled task)

1. Read `index.json` from the link above.
2. List the YouTube posts already made through vidIQ (`vidiq_social_post_list`, YouTube) and skip every
   episode whose exact title is already there.
3. For each remaining episode released between 3 hours and 4 days from now:
   download it and look at a few frames; stop and report if anything looks wrong;
   `vidiq_video_upload` with the episode's MP4 link; `vidiq_social_post_draft_create` for channel
   UCXz8SVTtE7r3RTsmi6ktwZQ with title, text (description), tags, categoryId 27, privacyStatus "public",
   publishAt, and for long videos `thumbnailImageId` (the thumbnail added with `vidiq_upload_image`);
   then `vidiq_social_post_publish`.
4. Tell Khara in Sorani Kurdish what was scheduled (title, release time in Baghdad time).

## Schedule (config.json)

- Find the Odd One Out (Short): Monday, Thursday at 11:00 New York time (19:00 Baghdad in winter).
- Guess the...! (Short): Wednesday, Friday at 11:00 New York time.
- What Should Pebble Do? (Short): Tuesday, Saturday at 11:00 New York time.
- Good Choices with Pebble and Msto (about 4 minutes, 16:9): once, Sunday 10 January 2027 at 09:00 New York time.
- Kids IQ Quiz (about 11 minutes, 16:9): Saturday at 09:00 New York time.
- Pebble and Msto Playtime (about 5.5 minutes, 16:9, learning games): Wednesday at 09:00 New York time,
  two hours before that day's Short.
- Videos go up a day or more early and stay private until release, so Khara can stop one in YouTube Studio.
- Each series counts its own episodes from its first release (`from`/`extra` in config.json).

## Rules that never change

- Sound effects only: no music, no voice.
- The videos teach and entertain: no dancing or anything like it.
- Pebble sounds small, high and glassy; Msto sounds like a soft fox cub, round and lower (wa, woo). They take turns and never
  talk over each other (`sfx.take_turns`).
- Every video carries the small round Pebble and Msto badge (`watermark.png`, drawn by `avatar.py`).
- The channel is set to "Made for kids"; never change it.
- Never upload the same episode twice. If YouTube's daily upload limit is reached, try again the next day.
