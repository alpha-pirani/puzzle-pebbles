# Puzzle Pebbles: automatic uploads

Two parts work together. Nobody has to do anything by hand.

## 1. GitHub makes the videos (`.github/workflows/render.yml`)

Every day at 05:17 UTC a GitHub Action runs `ci_render.py`. It renders every "Find the Odd One Out" Short
released in the next 9 days (each one only once), and saves them on the `videos` branch with `index.json`
(title, description, tags, release time for each episode). Public links:

- `https://raw.githubusercontent.com/alpha-pirani/puzzle-pebbles/videos/index.json`
- `https://raw.githubusercontent.com/alpha-pirani/puzzle-pebbles/videos/epNNN.mp4`

It can also be started by hand: Actions > Render upcoming Shorts > Run workflow.

## 2. Claude puts them on YouTube (a daily scheduled task)

1. Read `index.json` from the link above.
2. List the YouTube posts already made through vidIQ (`vidiq_social_post_list`, YouTube) and skip every
   episode whose exact title is already there.
3. For each remaining episode released between 3 hours and 4 days from now:
   download it and look at a few frames; stop and report if anything looks wrong;
   `vidiq_video_upload` with the episode's MP4 link; `vidiq_social_post_draft_create` for channel
   UCXz8SVTtE7r3RTsmi6ktwZQ with title, text (description), tags, categoryId 27, privacyStatus "public",
   publishAt; then `vidiq_social_post_publish`.
4. Tell Khara in Sorani Kurdish what was scheduled (title, release time in Baghdad time).

## Schedule (config.json)

- Release days: Monday, Wednesday, Friday at 15:00 New York time (23:00 Baghdad in winter).
- Videos go up a few days early and stay private until release, so Khara can stop one in YouTube Studio.
- Episode numbers count release days from `first_release`.

## Rules that never change

- Sound effects only: no music, no voice.
- The channel is set to "Made for kids"; never change it.
- Never upload the same episode twice. If YouTube's daily upload limit is reached, try again the next day.
