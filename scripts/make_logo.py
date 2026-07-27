#!/usr/bin/env python3
"""Regenerate the transparent logo assets from Design/Clueless.png.

The source is a white wordmark on a solid black field. Rather than threshold the
black away, which would leave the curves and the question mark visibly jagged,
this uses the source luminance directly as the alpha channel. White text becomes
fully opaque, the black field becomes fully transparent, and the antialiased
pixels in between keep their exact partial opacity.

Two variants are produced, because a single one is always invisible somewhere:

    assets/logo.png       black wordmark, for light backgrounds
    assets/logo-dark.png  white wordmark, for dark backgrounds

Run: python3 scripts/make_logo.py
"""

import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "Design", "Clueless.png")
ASSETS = os.path.join(ROOT, "assets")

PADDING = 48       # breathing room around the wordmark, in source pixels
INK_THRESHOLD = 40  # luminance above this counts as ink when finding the bounds


def build(source_path=SOURCE, out_dir=ASSETS):
    image = Image.open(source_path).convert("RGB")
    luminance = image.convert("L")

    # Crop to the wordmark itself. The source carries a lot of empty field, which
    # would otherwise become a large transparent margin that throws off centring.
    bounds = luminance.point(lambda v: 255 if v > INK_THRESHOLD else 0).getbbox()
    if bounds is None:
        raise SystemExit("no ink found in the source image")

    left, top, right, bottom = bounds
    width, height = image.size
    box = (max(0, left - PADDING), max(0, top - PADDING),
           min(width, right + PADDING), min(height, bottom + PADDING))
    alpha = luminance.crop(box)

    os.makedirs(out_dir, exist_ok=True)
    written = []
    for name, ink in (("logo.png", (0, 0, 0)), ("logo-dark.png", (255, 255, 255))):
        canvas = Image.new("RGBA", alpha.size, ink + (0,))
        canvas.putalpha(alpha)
        path = os.path.join(out_dir, name)
        canvas.save(path, optimize=True)
        written.append((path, canvas.size, os.path.getsize(path)))

    return written


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing source: {os.path.relpath(SOURCE, ROOT)}", file=sys.stderr)
        return 1
    for path, size, nbytes in build():
        print(f"  {os.path.relpath(path, ROOT):<24} {size[0]}x{size[1]}  {nbytes/1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
