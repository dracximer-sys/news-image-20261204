# BUILD-REPORT — news-image-20261204

Entry: "The World Today — 4 December 2026" — @drac-ximer
Bounty: `news-image-20261204`, $100, 50 places, closes 6 Dec 2026 07:00 WIB.
Repo: https://github.com/dracximer-sys/news-image-20261204

## Build steps (4 Des 2026, WIB)

1. Research — `research/berita-4des.md` (subagent, 43 stories verified
   against Reuters/BBC/CNN/AP/Le Monde/CoinDesk/UN News + primary sources).
   Top story Bitcoin crash cross-checked by the parent agent against
   CoinDesk live blog + 3 Dec market report: BTC $51,419, -11%, lowest
   since August 2024; $2.64bn liquidated; 4 Satoshi-era wallets moved
   50 BTC each.
2. Render — `python3 render_4dec.py` (Pillow, build-time only) → `entry.png`
   1024×1024 RGB.
3. Generate — `python3 gen_main.py` → `main.py` (stdlib only, base64 one
   line, EXPECTED_SHA256 self-check + base64 round-trip self-check).
4. Verify — render 3× byte-identical; main.py 3× exit 0, same sha256;
   fallback valid; key pixels; visual check.

## Verification results (4 Des 2026, ~10:05 WIB)

- Render: `python3 render_4dec.py` 3× — byte-identical every time,
  sha256 `d1db7b92110c15c17f95402612ddea6868b435eb7a6c9a1a3ea82564934de356`,
  385,150 bytes. Pins: 10, too-close pairs: none. Stories: 43 (5 top + 38).
- Photos verified: `bitcoin.jpg` 3248×2166 RGB, `kyiv.jpg` 3456×3456 RGB,
  `hormuz.jpg` 4110×4110 RGB — all real Commons photos, no AI images.
- Generate: `python3 gen_main.py` — EXPECTED_SHA256 and base64 round-trip
  verified against `entry.png` by the generator's own self-check.
- Run: `python3 main.py` 3× (separate `$MAKEFUN_OUTPUT_DIR`) — exit 0,
  all three outputs sha256-identical to `entry.png`.
- Fallback: `fallback_image()` returns a valid 1024×1024 RGB PNG
  (10,373 bytes, correct PNG header).
- Key pixels: masthead navy (11,30,58); breaking-bar edge red
  (198,12,48); ticker navy-dark (7,20,40); map sea (214,228,240);
  photo cards show real photo pixels; numbers box on paper (251,248,241).
- Visual check: full page read and inspected — masthead, BREAKING bar,
  3 photo cards, 2 text cards, map with 10 pins + key, numbers box,
  DATE CHECK box, 38-item list numbered 6–43, ticker — all legible,
  no overflow, no overlap.
- `entry.png`: 1024×1024 RGB, 385,150 bytes (< 1 MiB). It is NOT committed
  to the repo (the graded program `main.py` regenerates it).
