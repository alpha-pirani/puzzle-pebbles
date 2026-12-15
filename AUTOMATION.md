# Puzzle Pebbles: automatic uploads

A scheduled task runs this every day. It makes the next "Find the Odd One Out" Short, puts it on YouTube
through vidIQ as a scheduled video, and tells Khara.

## Schedule (config.json)

- Release days: Monday, Wednesday, Friday at 15:00 New York time (23:00 Baghdad in winter).
- The video is uploaded about a day before release and stays private until then, so Khara can watch it
  in YouTube Studio and stop it if something looks wrong.
- Episode numbers count release days from `first_release`. Episode 1 is the first hand-made Short.

## Steps for each run

1. `sh setup.sh`
2. Find the next due episode that is not yet in `published.json`:
   `python3 make_short.py --next` (renders it, about 30 seconds, and writes `out/episodes/epNNN/meta.json`).
   If that episode number is already in `published.json`, stop: nothing to do today.
3. Look at the check frames before uploading: `python3 make_short.py --episode NNN --stills`, then open the
   six `check_*.png` images. Stop and report if anything is cut off, overlapping or unreadable.
4. Put the MP4 in this repository's release `epNNN` as an asset, so it has a public link.
5. vidIQ: `vidiq_video_upload` with that public link, then `vidiq_social_post_draft_create` for the YouTube
   channel with `title`, `text` (the description), `tags`, `categoryId` 27, `privacyStatus` "public" and
   `publishAt` from meta.json, then `vidiq_social_post_publish`.
6. Add the episode to `published.json` (episode, title, publish time, vidIQ post id, YouTube link) and push.
7. Send Khara a short message in Sorani Kurdish: the title, the release time in Baghdad time, and the link.

## Rules that never change

- Sound effects only: no music, no voice.
- The channel is set to "Made for kids" in YouTube Studio; never change it.
- Never upload the same episode twice. If an upload fails because of YouTube's daily limit, try again the
  next day with the same video.
