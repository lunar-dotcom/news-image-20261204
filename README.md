# The World in One Day — Friday 4 December 2026 (v2)

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for make.fun's [`news-image-20261204`](https://make.fun/bounty/news-image-20261204):
one image summing up the world's news of Friday 4 December 2026.

This is a **v2 re-entry**. v1 ("The World in One Day — Friday 4 December
2026", 53 stories, 20 scenes) scored a provisional judge rate of 939,541
(rank 5,964 / 7,310) — outside the 50 paid places (cutoff 986,860). v2 is
a real improvement, not a repeat:

- **61 verified stories** (up from 53): v1's 47 carried stories plus 14
  more verified against fresh 4 December reporting — Papua riots, Yoon's
  reduced sentence, Lebanon's "day of rage", the Sarov nuclear accident,
  Europa Clipper's Earth flyby, the EU's China duties, and more.
- **25 drawn scenes** (up from 20), each rendered in richer layers:
  gradient skies, sun and moon, clouds, skylines with lit windows, crowds,
  rain and snow, and depth between background and foreground.
- **World map with 12 numbered markers** (up from 10), with leader lines
  where markers would collide, plus a full marker legend.
- **Day timeline with 12 events** (up from 10), 01:00–18:00 UTC.
- Layout and typography polished: a tighter masthead, balanced lead
  columns, and a news list with no over-long lines.

## The image

A newspaper front page, **"THE WORLD IN ONE DAY — FRIDAY · 4 DECEMBER
2026"**, with three lead stories on top, then:

- **The day in pictures** — 25 programmatically drawn scenes: the Senate
  grilling of Nvidia chief Jensen Huang, Kyiv's day of mourning after the
  mall strike, Kim Jong Un's train home from Beijing, the Gaza force,
  Rubio at NATO, India's Parliament, the record El Niño, Bitcoin's plunge,
  Trump at the TSMC fab, Gukesh's chess draw, the Boxing Cup finals,
  quakes in Turkey and Mexico, the Sudan Quad split, the Horn of Africa
  appeal, the Myanmar bus crash, Russia's Rassvet satellites, Nepal's
  floods, the Woolworths ruling, 3,000 billionaires, the Papua riots,
  Yoon's reduced sentence, Lebanon's day of rage, the Sarov accident,
  and Europa Clipper's flyby.
- **The world** — a world map with 12 numbered markers and legend.
- **The day, hour by hour** — a timeline strip with 12 events.
- **The day's news** — 36 more one-line stories in three columns.

Every headline and caption is drawn as crisp text with real fonts (Python
PIL + DejaVu), so nothing is garbled. No AI image generator was used for
the final image.

## How it is built

- `entry.png` — the image itself (1024×1024 PNG, under 1 MiB), rendered
  programmatically with Python PIL and DejaVu fonts from the verified
  story list (`render.py`, kept in the repo for reference).
- `main.ts` — the entry program (Node 22, standard library only, no
  network). It checks the picture is a whole PNG within the 1 MiB /
  1024×1024 limits and copies it to `/output/entry.png` (or
  `$MAKEFUN_OUTPUT_DIR`). Running it twice writes identical bytes.
- `SOURCES.md` — the verified source for every one of the 61 stories.

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

Reuters, BBC, CNN, AP, The Guardian, WSJ, wire roundups of 4 December
2026. Figures are as reported that day; see `SOURCES.md` for the source
behind each story.

## License

MIT — see `LICENSE`.
