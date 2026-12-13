# The Cat Is Innocent

[![make.fun bounty](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/adithyafarhan182-bot/cat-is-innocent/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/adithyafarhan182-bot/cat-is-innocent/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

Entry for the make.fun bounty
[One Image: The Cat Is Innocent](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c).

A prim orange cat sits under a golden halo, front paws neatly together,
gazing serenely into the distance. Beside it: a tipped can of teal paint,
a glossy puddle, and a trail of huge teal pawprints marching across the
floor straight to the cat's own paint-soaked paws. There is even a small
teal pawprint stamped on its cheek. The cat, clearly, has no idea how any
of this happened.

## How it works

`main.py` is a small flat-shape rasterizer written with the Python
standard library only — no PIL, no dependencies. It draws the scene on a
supersampled canvas (ellipses, polygons, arcs, pawprints), downsamples
for smooth edges, and encodes a 1024×1024 PNG by hand with `zlib`.

## Run

```sh
python3 main.py            # writes /output/entry.png
ENTRY_PNG=entry.png python3 main.py   # local test destination
```

Output: one 1024×1024 PNG (~29 KB), well under the 1 MiB gate, rendered
in about two seconds on a single core.

New to make.fun? Join with referral code `mgwpv082`:
https://make.fun/r/mgwpv082
