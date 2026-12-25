# Tongue Out, He Pours His Own Face

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg?utm_source=github&utm_medium=readme&utm_campaign=shiba-barista-1226)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/iqbalrebel27/shiba-barista-1226/rank.svg?utm_source=github&utm_medium=readme&utm_campaign=shiba-barista-1226)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/iqbalrebel27/shiba-barista-1226/reward.svg?utm_source=github&utm_medium=readme&utm_campaign=shiba-barista-1226)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

Entry for the make.fun bounty
[Shiba Barista Latte Art Sprint](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f):
a focused Shiba barista, tongue out in concentration, pours a tiny
portrait of his own face into the latte foam.

## Run

```sh
python3 main.py
```

Stdlib only, no network. Renders at 2048x2048 with scanline primitives
(gradients, layered shading, warm cafe light), box-downscales to
1024x1024 for anti-aliased edges, and writes `entry.png`
(<= 1 MiB) to `$MAKEFUN_OUTPUT_DIR`, `/output`, `output/`, or `./`
— first writable path wins.
