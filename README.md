# The World Today — 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/dracximer-sys/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/dracximer-sys/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

One image summing up 4 December 2026's world news: 43 verified, dated
stories from every region — a breaking ticker, three photo stories, two
more top stories, a world map with 10 numbered pins, the day in numbers,
a date check, and the rest of the day in brief.

Built for the make.fun bounty "Sum up 4 December's world news in one
image" — see https://make.fun.

## What's inside

- `entry.png` — the finished image (1024×1024).
- `render_4dec.py` — the renderer (Pillow). Rebuilds `entry.png` from the
  photos in `photos/` plus the story list in the script itself.
- `main.py` — standalone reproducer, standard library only. Decodes the
  embedded PNG and writes `entry.png`. No Pillow, no network.
- `research/berita-4des.md` — the 43 stories with dates and the date
  check (what was excluded and why).
- `photos/` — bitcoin.jpg, kyiv.jpg, hormuz.jpg (Wikimedia Commons,
  free licence).

## Run it

Rebuild the image from scratch (needs Pillow):

```sh
python3 render_4dec.py
```

Reproduce the image without any dependency (standard library only):

```sh
python3 main.py
```

Both commands are deterministic: run either twice and the sha256 of
`entry.png` stays the same.

## Date check

Every story is dated 4 December 2026 or earlier. Multi-day events are
dated as they happened: Bitcoin crash 3 Dec, Kyiv strikes 2–3 Dec,
Hormuz tanker 1–3 Dec, Huang public hearing 3 Dec, Ressa 2–3 Dec.
Excluded: the unverified "AI proves Riemann" claim, the Hegseth
replacement report (denied by Trump 4 Dec), and satirical "Mriya Report"
claims. Details in `research/berita-4des.md`.

## Licence

MIT — see `LICENSE`.
