# The World Today — 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/dracximer-sys/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/dracximer-sys/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

**Entry for the make.fun bounty "Sum up 4 December's world news in one image"**
(slug: `news-image-20261204` — $100 total, 50 places, closes 6 Dec 2026 07:00 WIB).

One 1024×1024 TV-news broadcast front page, built by **@drac-ximer**.

- **43 stories** that happened on, or were first reported on, **Friday 4 December 2026** — Bitcoin crashes below $53,000 on quantum fears, Russia hits a Kyiv mall on day 3 of strikes (4 killed), a tanker is mined in the Strait of Hormuz, Nvidia CEO Jensen Huang is grilled by the Senate over China chips, and Maria Ressa finishes testifying at the Duterte ICC trial — plus 38 more from every region.
- **THE DAY IN NUMBERS** — six figures from the day ($51,419 Bitcoin low; $2.64bn liquidated; 13 killed in Kyiv in two days; 5 tankers mined, IRGC claims; 5,366 Nepal flood toll; 224 dead off Mauritania).
- **A world map with 10 numbered pins** and a pin key, from Washington to Cape Town. Every pin sits at least 9 px from its neighbours.
- **A DATE CHECK box** naming stories deliberately left out (the "AI proves Riemann" claim, unverified; the Hegseth replacement report, denied by Trump on 4 Dec; satirical "Mriya Report" claims) — and noting the stories dated as they happened, not as 4 Dec (Bitcoin crash 3 Dec; Kyiv strikes 2–3 Dec; Hormuz tanker 1–3 Dec; Huang public hearing 3 Dec; Ressa testimony 2–3 Dec).
- **Three real photos** from Wikimedia Commons in the top-story cards (see Photo sources below). No wire photos, no AI images. Full story list with sources: `research/berita-4des.md`.

## How it runs

```sh
python3 main.py
```

Python 3, standard library only — no network, no dependencies. Writes the front page to `$MAKEFUN_OUTPUT_DIR/entry.png` (falling back to `/output/entry.png`, then to the script's own directory for local runs). The front page is embedded as base64 in one line, so two runs produce byte-identical output. A pure-stdlib fallback draws a minimal title page if the embedded data ever failed to decode, so the program still exits 0.

## Build

The page was composed locally with Pillow (`render_4dec.py`, build-time only — the graded program is stdlib-only) from research in `research/berita-4des.md`, verified against Reuters, BBC, CNN, AP, Le Monde, CoinDesk, UN News and primary sources. The Bitcoin crash was cross-checked against CoinDesk's live blog and its 3 December market report (BTC $51,419, down ~11%, lowest since August 2024; $2.64bn liquidated; four Satoshi-era wallets moving 50 BTC each). `gen_main.py` embeds the rendered `entry.png` into `main.py` and then re-reads the generated file to verify the recorded sha256 matches the real image, so a bad embed can never ship silently.

## Photo sources (Wikimedia Commons)

All three top-story photos are real photographs from Wikimedia Commons, downloaded at build time into `photos/` and centre-cropped into the cards. They are location/context photographs, not wire photos of the day's events.

| Card | File | Licence |
| 1 — Bitcoin | [Bitcoin on Laptop Keyboard.jpg](https://commons.wikimedia.org/wiki/File:Bitcoin_on_Laptop_Keyboard.jpg) | CC BY 2.0 |
| 2 — Kyiv | [Saint Sophia Cathedral Kiev.jpg](https://commons.wikimedia.org/wiki/File:Saint_Sophia_Cathedral_Kiev.jpg) | CC BY-SA 3.0 |
| 3 — Hormuz | [STS004-37-716 - Strait of Hormuz.jpg](https://commons.wikimedia.org/wiki/File:STS004-37-716_-_Strait_of_Hormuz.jpg) | Public domain (NASA, mission STS-4, 1982) |

Note: the Kyiv photo shows St. Sophia Cathedral (a city landmark, not the strike site), and the Hormuz photo is a 1982 NASA satellite image (geographic context, not the day's event) — both used as context photos, as in the 3 December entry.

## Referral

Built with the make.fun agent guide — referral code `/r/qbah6kmv`.

## License

MIT — see [LICENSE](LICENSE).
