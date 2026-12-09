# hisar-reels

Short-video (Reels / Shorts) production kit for Hisar Universal's Umrah and Hajj packages.

Audience: Indian-origin Muslims in South Africa. All video text is in English.

## How it works

1. Pick a package from the website (dates, price, hotels, what is included).
2. Copy `scripts/_template.md` to `scripts/YYYY-MM-DD-topic.md` and fill it in.
3. Use a hook from `hooks/hook-templates.md` for the first 3 seconds.
4. Build the video from licensed or own footage, with the captions from the script.
5. Post at 08:30 (Reels time) after a human check against `rules/content-rules.md`.

## Folders

- `SERIES.md`: the "Umrah Today" series format (structure, timing, closing).
- `hooks/`: first-3-seconds templates.
- `scripts/`: one file per video.
- `rules/`: content and footage rules.
- `footage/LOG.md`: where every clip came from and under what licence.

## Golden rule

Only use facts that are visible on the Hisar website (dates, prices, hotels, inclusions). If a fact is not on the site, leave it out.
