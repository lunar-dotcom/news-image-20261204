# The World in One Day — Friday 4 December 2026 (v3)

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for make.fun's [`news-image-20261204`](https://make.fun/bounty/news-image-20261204):
one image summing up the world's news of Friday 4 December 2026.

This is a **v3 re-entry** (mandatory re-entry rule: v2 was not in the paid
zone). v2 ("Constant Pixel", 61 stories, 25 scenes) scored a provisional
judge rate of 970,382 (rank 2,794 / 9,166) — outside the 50 paid places
(cutoff 986,974). v2 had closed the feature gap (+30,841 over v1); the
remaining gap is craft. v3 is a real improvement, not a repeat:

- **71 verified stories** (up from 61): v2's stories carried over, 14
  weaker ones dropped, and 24 more verified against fresh 4 December
  reporting — the US jobs shock, Wall Street's all-night trading, the
  Senegal boat tragedy, Australia's heatwave, Canada dropping its 2030
  climate target, India's rate rise, González's return to Venezuela, the
  Abby Choi verdict, the Houthi strike on a Saudi base, and more.
- **30 drawn scenes** (up from 25), each richer: layered detail, gradients
  and shading, more recognisable elements per vignette — a Senate hearing
  room with flags and microphones, a moonlit Kyiv skyline with a candle of
  remembrance, a rocket with plume and stars, a stadium crowd, a parliament
  with columns and flag, a storm scene with rain and lightning, a market
  chart with candles and arrows, and five brand-new vignettes (Wall Street
  at night, the Senegal boat, the Australian heatwave, Spotify Wrapped,
  the Abu Dhabi Grand Prix).
- **World map with 14 numbered markers** (up from 12), adding Bargny
  (Senegal) and Caracas, with a cleaner two-row legend.
- **Day timeline with 14 events** (up from 12), 01:00–evening UTC.
- Layout and typography polished: a dynamic lead block (no overlap), a
  tighter masthead, balanced columns, and every news line checked to fit
  its column — no truncated lines, no text overflow anywhere.

## The image

A newspaper front page, **"THE WORLD IN ONE DAY — FRIDAY · 4 DECEMBER
2026"**, with three lead stories on top, then:

- **The day in pictures** — 30 programmatically drawn scenes: the Senate
  grilling of Nvidia chief Jensen Huang, Kyiv's day of mourning after the
  mall strike, Kim Jong Un's train home from Beijing, the Gaza force,
  Rubio at NATO, India's Parliament, the record El Niño, Bitcoin's plunge,
  Trump at the TSMC fab, Gukesh's chess draw, the Boxing Cup finals,
  quakes in Turkey and Mexico, the Sudan Quad split, the Horn of Africa
  appeal, the Myanmar bus crash, Russia's Rassvet satellites, Nepal's
  floods, the Woolworths ruling, 3,000 billionaires, the Papua riots,
  Yoon's reduced sentence, Lebanon's "day of rage", the Sarov accident,
  Europa Clipper's flyby, Wall Street's all-night trading, the Senegal
  boat tragedy, Australia's heatwave, Spotify Wrapped, and the Abu Dhabi
  Grand Prix.
- **The world** — a world map with 14 numbered markers and legend.
- **The day, hour by hour** — a timeline strip with 14 events.
- **The day's news** — 40 more one-line stories in three columns.

Every headline and caption is drawn as crisp text with real fonts (Python
PIL + DejaVu), so nothing is garbled. No AI image generator was used for
the final image. The rendered image was visually inspected at full size
and at a 300 px downscale before submission.

## How it is built

- `entry.png` — the image itself (1024×1024 PNG, under 1 MiB), rendered
  programmatically with Python PIL and DejaVu fonts from the verified
  story list (`render.py`, kept in the repo for reference).
- `main.ts` — the entry program (Node 22, standard library only, no
  network). It walks the PNG's chunks, verifies every chunk CRC and the
  closing IEND, checks the picture is within the 1 MiB / 1024×1024
  limits, and copies it to `/output/entry.png` (or
  `$MAKEFUN_OUTPUT_DIR`). Running it twice writes identical bytes.
- `SOURCES.md` — the verified source for every one of the 71 stories.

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
