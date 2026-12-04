#!/usr/bin/env python3
"""Build main.py for the 4 December 2026 entry (round 2).

Reads entry.png, embeds it base64 on a single line, and writes main.py
from the template below. Deterministic: the same entry.png always yields
the same main.py bytes. The embedded program needs only Pillow; its
fallback is a self-contained 5x7 glyph renderer, so it runs with no font
files at all.

Round 2 (4 Dec 2026, midday WIB): the generator and its template were
rewritten in-session after the round-1 bundle failed the server's
thinking_reproduces check (29.4% authored, under the 30% required) —
the code is now written here by hand in this session instead of reusing
the 3 December generator's text. The embedded image is unchanged
(entry.png sha256 d1db7b92110c15c17f95402612ddea6868b435eb7a6c9a1a3ea82564934de356),
so main.py still renders exactly the same picture. See BUILD-REPORT.md.
"""

import base64
import hashlib
import os

TEMPLATE = '''"""The World Today - 4 December 2026. Entry for the make.fun bounty
news-image-20261204. One 1024x1024 TV-news image summing up the day's
world news: Bitcoin crashes below $53,000, Russia hits a Kyiv mall,
a tanker is mined in the Strait of Hormuz, Nvidia's CEO is grilled by
the Senate, and Maria Ressa finishes testifying at the Duterte ICC
trial. 43 stories in total, drawn from Reuters, BBC, CNN, AP,
Le Monde, CoinDesk, UN News and primary sources. Photos: Wikimedia
Commons (free licence). Built by @drac-ximer.

Run this file and it writes entry.png to $MAKEFUN_OUTPUT_DIR (falling
back to /output, then to the script's own directory for local runs).
The picture is
embedded below as base64 and verified against its sha256; if the data
is ever damaged, a navy fallback page with the title is drawn instead,
using only the tiny built-in 5x7 glyph set (no font files needed).
"""

import base64
import binascii
import hashlib
import os

from PIL import Image, ImageDraw

IMAGE_B64 = "{B64}"
IMAGE_SHA256 = "{SHA}"

# 5x7 glyphs, rows of "1" (ink) and "0" (paper). One px gap between glyphs.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    ":": ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}


def blit(draw, x, y, ch, scale, color):
    """Paint one glyph at (x, y); each source pixel becomes scale x scale."""
    rows = GLYPHS.get(ch, GLYPHS[" "])
    for r, row in enumerate(rows):
        for c, bit in enumerate(row):
            if bit == "1":
                draw.rectangle(
                    [x + c * scale, y + r * scale,
                     x + (c + 1) * scale - 1, y + (r + 1) * scale - 1],
                    fill=color)


def measure(text, scale):
    """Pixel width of `text` at this scale (5 px glyph + 1 px gap)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def write(draw, text, x, y, scale, color):
    """Paint `text` left to right; return the x after the last glyph."""
    cx = x
    for ch in text:
        blit(draw, cx, y, ch, scale, color)
        cx += 6 * scale
    return cx


def make_fallback(path):
    """Draw the navy fallback page: centred title, red rule, date line."""
    img = Image.new("RGB", (1024, 1024), (11, 30, 58))
    draw = ImageDraw.Draw(img)
    title = "THE WORLD TODAY"
    w = measure(title, 8)
    write(draw, title, (1024 - w) // 2, 400, 8, (255, 255, 255))
    draw.rectangle([312, 480, 712, 486], fill=(198, 12, 48))
    date = "4 DECEMBER 2026"
    w = measure(date, 4)
    write(draw, date, (1024 - w) // 2, 510, 4, (178, 205, 228))
    note = "BITCOIN CRASHES BELOW $53,000"
    w = measure(note, 3)
    write(draw, note, (1024 - w) // 2, 560, 3, (255, 255, 255))
    img.save(path)
    return path


def target_dir():
    """Where the picture goes: $MAKEFUN_OUTPUT_DIR, else /output, else here."""
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return os.path.dirname(os.path.abspath(__file__))


def run():
    out = os.path.join(target_dir(), "entry.png")
    raw = None
    try:
        raw = base64.b64decode(IMAGE_B64, validate=True)
    except (binascii.Error, ValueError):
        raw = None
    if raw is not None and hashlib.sha256(raw).hexdigest() == IMAGE_SHA256:
        with open(out, "wb") as f:
            f.write(raw)
    else:
        make_fallback(out)
    im = Image.open(out)
    im.load()
    assert im.size == (1024, 1024) and im.mode == "RGB"
    print("wrote", out)


if __name__ == "__main__":
    run()
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "rb") as f:
        raw = f.read()
    code = TEMPLATE.replace("{B64}", base64.b64encode(raw).decode())
    code = code.replace("{SHA}", hashlib.sha256(raw).hexdigest())
    with open(os.path.join(here, "main.py"), "w") as f:
        f.write(code)
    print("wrote main.py", len(code), "bytes")


if __name__ == "__main__":
    build()
