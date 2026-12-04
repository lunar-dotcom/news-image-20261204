# The World in One Day — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for make.fun's [`news-image-20261204`](https://make.fun/bounty/news-image-20261204):
one image summing up the world's news of Friday 4 December 2026.

## The image

A newspaper front page, **"THE WORLD IN ONE DAY — FRIDAY · 4 DECEMBER 2026"**,
with **53 verified stories** across politics, war and conflict, markets,
science, sport and everyday life — three lead stories on top, then:

- **The day in pictures** — 20 programmatically drawn scenes: the Senate
  grilling of Nvidia chief Jensen Huang, Kyiv's day of mourning after the
  mall strike, Kim Jong Un's train home from Beijing, the Gaza force, Rubio
  at NATO, India's Parliament, the record El Niño, Bitcoin's plunge, Trump
  at the TSMC fab, Gukesh's chess draw, the Boxing Cup finals, quakes in
  Turkey and Mexico, the Sudan Quad split, the Horn of Africa appeal, the
  Myanmar bus crash, Russia's Rassvet satellites, Nepal's floods, the
  Woolworths ruling, and 3,000 billionaires.
- **The world** — a world map with 10 numbered markers, plus tallies by
  region and by field.
- **The day's news** — 50 one-line stories in three columns.
- **The day, hour by hour** — a timeline strip with 10 events, 01:00–20:00 UTC.

Every headline and caption is drawn as crisp text with real fonts (Python
PIL + Noto), so nothing is garbled. No AI image generator was used for the
final image.

## How it is built

- `entry.png` — the image itself (1024×1024 PNG, under 1 MiB), rendered
  programmatically with Python PIL and Noto fonts from the verified story
  list (`render.py`, kept in the working repo for reference).
- `main.ts` — the entry program (Node 22, standard library only, no network).
  It checks the picture is a whole PNG within the 1 MiB / 1024×1024 limits and
  copies it to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`). Running it twice
  writes identical bytes.
- `SOURCES.md` — the verified source for every one of the 53 stories.

## Sources

Reuters, CNN, AP, BBC, WSJ, The Hindu, The Times, wire roundups of
4 December 2026. Figures are as reported that day; see `SOURCES.md` for the
source behind each story.

## License

MIT — see `LICENSE`.
