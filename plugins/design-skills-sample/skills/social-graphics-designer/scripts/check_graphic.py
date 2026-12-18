#!/usr/bin/env python3
"""Check a rendered social graphic against its preset and write a safe-zone overlay preview.

  python3 check_graphic.py post.png --preset ig-portrait            # size check + post.safe.png overlay
  python3 check_graphic.py thumb.png --preset youtube-thumb --small # also writes a phone-size preview (thumb.small.png)

Needs Pillow (pip install pillow). Exit code 1 when the size does not match the preset.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

# name: (width, height, [(x, y, w, h) areas covered by UI or cropped]), margin
PRESETS = {
    "ig-square": (1080, 1080, [], 60),
    "ig-portrait": (1080, 1350, [(0, 0, 34, 1350), (1046, 0, 34, 1350)], 60),
    "story": (1080, 1920, [(0, 0, 1080, 250), (0, 1580, 1080, 340)], 60),
    "youtube-thumb": (1280, 720, [(1060, 640, 220, 80)], 40),
    "linkedin": (1200, 627, [], 48),
    "linkedin-square": (1200, 1200, [], 60),
    "x-post": (1600, 900, [], 64),
    "pinterest": (1000, 1500, [(0, 1300, 1000, 200)], 50),
    "fb-cover": (1640, 624, [(0, 0, 1640, 112), (0, 512, 1640, 112)], 40),
    "og-image": (1200, 630, [], 60),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--preset", required=True, choices=sorted(PRESETS))
    ap.add_argument("--small", action="store_true", help="also save a preview at phone feed size")
    a = ap.parse_args()
    w, h, covered, margin = PRESETS[a.preset]
    p = Path(a.png)
    im = Image.open(p).convert("RGB")
    ok = im.size == (w, h)
    print(f"{p.name}: {im.size[0]}x{im.size[1]} (preset {a.preset} wants {w}x{h}) {'OK' if ok else 'WRONG SIZE'}")
    if im.size != (w, h):
        ratio_ok = abs(im.size[0] / im.size[1] - w / h) < 0.01
        if ratio_ok:
            print("  same aspect ratio: resize with Pillow (Image.LANCZOS) or render with --scale 1")
    ov = im.resize((w, h)).copy()
    d = ImageDraw.Draw(ov, "RGBA")
    for x, y, cw, ch in covered:
        d.rectangle([x, y, x + cw, y + ch], fill=(255, 0, 80, 90))
    d.rectangle([margin, margin, w - margin, h - margin], outline=(0, 200, 255, 255), width=3)
    out = p.with_suffix(".safe.png")
    ov.save(out)
    print(f"  overlay: {out} (pink = covered by platform UI, blue box = keep text inside)")
    if a.small:
        sw = 168 if a.preset == "youtube-thumb" else 360
        sm = im.resize((sw, round(sw * h / w)), Image.LANCZOS)
        sp = p.with_suffix(".small.png")
        sm.save(sp)
        print(f"  phone-size preview: {sp} ({sm.size[0]}px wide) - is the headline still readable?")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
