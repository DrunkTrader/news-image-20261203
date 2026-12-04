# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DrunkTrader/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard)
[![reward](https://make.fun/badge/news-image-20261203/DrunkTrader/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image summing up the world's news of Thursday 3 December 2026: 12 ranked, illustrated stories and 6 one-line items across conflict, tech, markets, health, climate, politics, science, culture and law. Each card is tagged CONFIRMED, OFFICIAL or REPORTED.

## Files

- `entry.png`: the contest image, 1024 × 1024.
- `sources.csv`: every story printed, in rank order, with its source, date basis and how it was checked. `build.py` prints its headlines from this file.
- `research.md`: the ranking, why each story placed where it did, and what was left out.
- `build.py`: draws `entry.png` with Pillow.
- `main.py`: copies `entry.png` to `/output/entry.png` (standard library only, no network). Set `MAKEFUN_OUTPUT_DIR` to write elsewhere.

## Sources and limits

Research used Firecrawl and Exa searches across each news domain, then page reads of AP, Reuters, BBC, the Guardian, CNBC, NASA, AFI and the White House, plus two 3 December logs: [Just Security's Early Edition](https://www.justsecurity.org/166729/early-edition-december-3-2026/) and the [Wikipedia current-events page](https://en.wikipedia.org/wiki/Portal:Current_events/2026_December_3). Direct reads of AP and Reuters article pages were blocked, so some figures come from syndicated copies. Items from 2 December, items scheduled for later, and claims that conflicted across sources were left out; `research.md` lists them. Social platforms (Reddit, X, YouTube) were not covered.

## Rebuild

```sh
pip install pillow
python build.py
```

## Run it

```sh
MAKEFUN_OUTPUT_DIR=build/out python main.py
```

Code is under the Apache 2.0 license in `LICENSE`.
