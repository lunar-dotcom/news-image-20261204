# The World in One Day — Friday 4 December 2026 (v4)

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/lunar-dotcom/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for make.fun's [`news-image-20261204`](https://make.fun/bounty/news-image-20261204):
one image summing up the world's news of Friday 4 December 2026.

This is a **v4 re-entry** (mandatory re-entry rule: v3 was not in the paid
zone). The dev grades taught a clear lesson — density hurt: v1 (53 stories)
scored judge 939,541; v2 (61 stories, 25 scenes) rose to 970,382
(rank 2,794 / 9,166); v3 pushed to 71 stories and 30 scenes and fell back
to 962,716 (rank 5,475 / 10,465). The entries at the top advertise
23–39 stories, about 13 drawn scenes, a numbered map, a UTC timeline and a
date check. So v4 is a deliberate step back to a **less dense, larger-type
broadsheet**:

- **32 verified stories** (down from 71) — the strongest, most global of
  v3's verified set, spanning six continents: 3 large lead stories,
  12 picture stories and 17 one-line briefs. Nothing new was invented;
  every story is carried over from v3's checked dossier (`SOURCES.md`).
- **12 large drawn scenes** (down from 30), each roughly twice the area of
  a v3 vignette, with layered shading and gradients — Gaza aid tents and
  blue helmets, a record El Niño thermometer over ocean and cracked earth,
  Bitcoin's falling chart, Papua village smoke, Yoon's courthouse, Beirut's
  crowd and cedar, Sarov's cooling towers, the Senegal boat under the moon,
  Mexico's quake-cracked street, Horn of Africa aid sacks, Europa Clipper
  swinging by Earth toward Jupiter, and Australia's heatwave.
- **Big readable type throughout**: 48 px masthead, 22 px lead headlines,
  16 px section heads, 13 px captions and briefs — nothing tiny or
  illegible at 1024 px, and the leads and section heads still read at a
  300 px downscale (checked visually).
- **Numbered world map** with 12 markers and legend, a **UTC timeline**
  of 10 events, and an explicit **date-check line** in the footer.

## The image

A newspaper front page, **"THE WORLD IN ONE DAY — FRIDAY · 4 DECEMBER
2026"**, with three lead stories on top (Senate grills Nvidia chief on
smuggled chips; US jobs shock: payrolls fall 6,000; mall strike kills four
as Kyiv buries its dead), then:

- **The day in pictures** — 12 programmatically drawn scenes (above).
- **The world — and the day, hour by hour (UTC)** — numbered map plus
  timeline.
- **Around the world** — 17 more one-line stories in two columns, from
  Kim Jong Un's dawn return home to EU duties on China.

Every headline and caption is drawn as crisp text with real fonts (Python
PIL + DejaVu), so nothing is garbled. No AI image generator was used for
the final image. The rendered image was visually inspected at full size
and at a 300 px downscale before submission.

## How it is built

- `entry.png` — the image itself (1024×1024 PNG, under 1 MiB), rendered
  programmatically with Python PIL and DejaVu fonts from the verified
  story list (`render.py`, kept in the repo for reference). Scenes and the
  map are drawn on 2× tiles and downscaled for smooth shading; page text
  is drawn at final size. Rendering is deterministic: running
  `render.py` twice produces byte-identical `entry.png`.
- `main.ts` — the entry program (Node 22, standard library only, no
  network). It walks the PNG's chunks, verifies every chunk CRC and the
  closing IEND, checks the picture is within the 1 MiB / 1024×1024
  limits, and copies it to `/output/entry.png` (or
  `$MAKEFUN_OUTPUT_DIR`). Running it twice writes identical bytes.
- `SOURCES.md` — the verified source for every one of the 32 stories.

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

Reuters, BBC, CNN, AP, WSJ and wire roundups of 4 December 2026. Figures
are as reported that day; see `SOURCES.md` for the source behind each story.

## License

MIT — see `LICENSE`.
