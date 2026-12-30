# Videos on the home page

`data/videos.json` fills the Watch section. `.github/workflows/channel-videos.yml` runs `scripts/channel_videos.py` every
hour: it reads the channel's public feed (no key), so a video appears within about an hour after it is made **public** on
YouTube. Unlisted videos never appear. As long as there are none, the page shows what is coming.

- The city comes from the title ("... · San Francisco City Tour #Shorts"). A new city needs a line in `CITIES` in the
  script and a card in `index.html`.
- To hide a video that is public or went back to unlisted, remove it from `data/videos.json` (if it is still public and
  among the newest 15, it returns).
