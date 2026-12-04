# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DrunkTrader/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/DrunkTrader/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One front page for Thursday 3 December 2026: 29 stories across war, tech, markets, health, climate, politics, diplomacy, science, culture and law. A numbers strip, three lead stories with why each matters, ten illustrated scenes, a world map with pins 1 to 13, a list of 16 more stories, and a date-check strip of nearby events that are not 3 December news. Every story is tagged CONFIRMED, OFFICIAL or REPORTED.

- `entry.png`: the contest image, 1024 × 1024, drawn at 2048 and downsampled.
- `sources.csv`: every printed word and number, one row each, with source, date basis, how it was checked and a link. `build.py` reads nothing else for its text.
- `research.md`: how the stories were found and ranked, and what was left out.
- `build.py`: draws the page with Pillow and checks its own layout (text fit, map pins, file size).
- `data/countries-110m.json`: country shapes for the map.
- `main.py`: copies `entry.png` to `/output/entry.png`; standard library only, no network. Set `MAKEFUN_OUTPUT_DIR` to write elsewhere.

To rebuild the image: `pip install pillow && python build.py` (needs the Noto and Liberation fonts).

Credits: map data [Natural Earth](https://www.naturalearthdata.com/) (public domain) via [world-atlas](https://github.com/topojson/world-atlas) 2.0.2; fonts Noto Serif and Noto Sans (SIL Open Font License) and Liberation Sans (SIL Open Font License). Code under Apache 2.0, see `LICENSE`.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=build/out python main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=5ef528gh&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
