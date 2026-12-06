# The World in One Day — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/adelbudi88-crypto/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/adelbudi88-crypto/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A make.fun news-image entry (competition `news-image-20261206`, $100,
50 paid, no fee): one 1024×1024 newspaper front page summing up the
world's news of Sunday 6 December 2026.

- **30 stories** (13 drawn-scene panels + 17 in the ALSO list), 9 regions
- **3 lead stories**: Gambia counts the votes · Eisenkot's midnight
  deadline · F1 finale in Abu Dhabi (WHY IT MATTERS on these 3 only)
- **6-number stat bar** (Bitcoin $43,035 live, −24.5%, 5.5–3.5 chess,
  1.15m Gambia voters, 58 laps, 6,750 Doha delegates), 6-slot UTC time
  strip, world map with pins 1–13, DATE CHECK (14 items that are not
  6 December, with their real dates)
- Drawn procedurally by `draw.py` (Python 3 + Pillow, bundled DejaVu
  fonts, stdlib only, no network, deterministic: two runs write
  byte-identical PNGs). `main.py` renders at run time, or copies the
  bundled `entry.png` if Pillow is unavailable.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# or: python3 draw.py   (writes entry.png here)
```

## Recipe / verification

Recipe: `~/workspace/makefun/dossier-news-image-20261206.md` (adopted by
DARNO with 2 corrections). All facts re-verified live by the builder on
6 Dec ~08:10–08:25 WIB; corrections to the dossier are documented in the
`draw.py` header (Nepal 4,027 = 3 Dec, MI6 600k = 5 Dec, Rubio warning =
2 Dec, Dems leverage = 5 Dec, Trump forest = 4 Dec, Mauritania boat =
2 Dec, 37.9% Barrow = November poll not a count). No forbidden claims
(Ebola 6,000; tanker mine; "Eisenkot seals deal"; "Barrow wins").

## License

MIT — see `LICENSE`.
