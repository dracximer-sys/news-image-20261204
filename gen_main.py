#!/usr/bin/env python3
"""Generate main.py for the 4 December 2026 entry.

Build-time only. Reads entry.png (rendered by render_4dec.py), base64-encodes
it into main.py, and records its sha256 so main.py can verify the embedded
bytes at run time. The generated main.py is stdlib-only and network-free.

After writing main.py, this generator re-reads the file it just wrote,
extracts the EXPECTED_SHA256 it recorded, and checks it against the sha256
of entry.png — so a bad embed can never ship silently. It also asserts the
embedded base64 decodes back to exactly the entry.png bytes.
"""

import base64
import hashlib
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_PATH = os.path.join(HERE, "entry.png")
OUT_PATH = os.path.join(HERE, "main.py")

TEMPLATE = '''"""The World Today \\u2014 Friday, 4 December 2026.

Entry for the make.fun bounty "Sum up 4 December's world news in one
image" (slug news-image-20261204), by @drac-ximer. Python 3, standard
library only \\u2014 no network, no dependencies. Writes the front page to
$MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output/entry.png, then to
the script's own directory for local runs). The front page is embedded as
base64 in one line, so two runs produce byte-identical output. A
pure-stdlib fallback draws a minimal title page if the embedded data ever
failed to decode, so the program still exits 0.
"""

import base64
import hashlib
import os
import struct
import sys
import zlib

IMAGE_B64 = "{b64}"

W, H = 1024, 1024
PAPER = (251, 248, 241)
INK = (17, 17, 17)
NAVY = (11, 30, 58)

EXPECTED_SHA256 = "{sha256}"


def output_path():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if outdir:
        return os.path.join(outdir, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


# Minimal 5x7 bitmap font, used only by the fallback. Rows are 7 strings
# of 5 chars each, "1" = pixel.
GLYPHS = {{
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
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}}


def chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def fallback_image():
    """Minimal title page, drawn with the stdlib only."""
    px = bytearray()
    for yy in range(H):
        px.append(0)
        colour = NAVY if yy < 76 else PAPER
        px.extend(bytes(colour) * W)

    def draw_text(s, y0, scale, colour, x0=None):
        total = sum(len(GLYPHS.get(ch, GLYPHS[" "])[0]) + 1
                    for ch in s) * scale
        x = x0 if x0 is not None else (W - total) // 2
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        for sy in range(scale):
                            oy = y0 + gy * scale + sy
                            for sx in range(scale):
                                ox = x + gx * scale + sx
                                i = oy * (1 + W * 3) + 1 + ox * 3
                                px[i:i + 3] = bytes(colour)
            x += (len(glyph[0]) + 1) * scale

    # Red LIVE chip, top left.
    for yy in range(14, 46):
        for xx in range(24, 140):
            i = yy * (1 + W * 3) + 1 + xx * 3
            px[i:i + 3] = bytes((198, 12, 48))
    draw_text("LIVE", 16, 4, (255, 255, 255), x0=36)

    draw_text("THE WORLD TODAY", 430, 10, NAVY)
    draw_text("FRIDAY, 4 DECEMBER 2026", 530, 5, INK)
    draw_text("43 STORIES", 600, 5, INK)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(bytes(px))) + chunk(b"IEND", b""))
    return png


def main():
    path = output_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    data = None
    if IMAGE_B64:
        try:
            data = base64.b64decode(IMAGE_B64, validate=True)
            if not data.startswith(b"\\x89PNG"):
                data = None
            elif hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
                data = None
        except Exception:
            data = None
    if data is None:
        data = fallback_image()
    with open(path, "wb") as f:
        f.write(data)
    print("wrote", path, len(data), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def main():
    with open(PNG_PATH, "rb") as f:
        png = f.read()
    sha = hashlib.sha256(png).hexdigest()
    b64 = base64.b64encode(png).decode("ascii")
    with open(OUT_PATH, "w") as f:
        f.write(TEMPLATE.format(b64=b64, sha256=sha))
    print("wrote", OUT_PATH, "sha256", sha, "png bytes", len(png))
    # Self-check: re-read the file just written and verify the recorded
    # EXPECTED_SHA256 and the embedded base64 round-trip exactly.
    with open(OUT_PATH) as f:
        written = f.read()
    m = re.search(r'EXPECTED_SHA256 = "([0-9a-f]{64})"', written)
    assert m and m.group(1) == sha, "EXPECTED_SHA256 mismatch in main.py"
    m2 = re.search(r'IMAGE_B64 = "([A-Za-z0-9+/=]+)"', written)
    assert m2 and base64.b64decode(m2.group(1)) == png, \
        "embedded base64 does not round-trip to entry.png"
    print("verified: EXPECTED_SHA256 and base64 round-trip match entry.png")


if __name__ == "__main__":
    main()
