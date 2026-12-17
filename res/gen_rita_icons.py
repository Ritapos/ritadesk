#!/usr/bin/env python3
"""Build RitaDesk square icons from the RitaPOS wordmark."""

import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def crop_mark(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    pixels = rgba.load()
    width, height = rgba.size
    ys, xs = [], []
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a > 20 and (r, g, b) != (0, 0, 0) and b > 80:
                xs.append(x)
                ys.append(y)
    if not xs:
        return rgba
    left, right = min(xs), max(xs)
    # Wordmark: take the leftmost circular P (about the first 22% of blue ink).
    mark_right = left + int((right - left) * 0.22)
    top, bottom = min(ys), max(ys)
    pad = 8
    box = (
        max(0, left - pad),
        max(0, top - pad),
        min(width, mark_right + pad),
        min(height, bottom + pad),
    )
    return rgba.crop(box)


def square_on_black(mark: Image.Image, size: int) -> Image.Image:
    mark = mark.convert("RGBA")
    side = max(mark.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 255))
    canvas.paste(mark, ((side - mark.width) // 2, (side - mark.height) // 2), mark)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def make_transparent_wordmark(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    pixels = rgba.load()
    width, height = rgba.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if r < 15 and g < 15 and b < 15:
                pixels[x, y] = (0, 0, 0, 0)
    return rgba


def write_png(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wordmark", type=Path)
    src = Image.open(parser.parse_args().wordmark)
    mark = crop_mark(src)
    wordmark = make_transparent_wordmark(src)

    write_png(square_on_black(mark, 1024), ROOT / "res" / "icon.png")
    write_png(square_on_black(mark, 1024), ROOT / "res" / "mac-icon.png")
    write_png(square_on_black(mark, 32), ROOT / "res" / "32x32.png")
    write_png(square_on_black(mark, 128), ROOT / "res" / "128x128.png")
    write_png(square_on_black(mark, 256), ROOT / "res" / "128x128@2x.png")
    write_png(square_on_black(mark, 256), ROOT / "flutter" / "assets" / "icon.png")
    write_png(wordmark, ROOT / "flutter" / "assets" / "logo.png")
    write_png(wordmark, ROOT / "flutter" / "assets" / "logo_dark.png")
    write_png(wordmark, ROOT / "flutter" / "assets" / "logo_light.png")

    iconset = ROOT / "flutter" / "macos" / "Runner" / "AppIcon.iconset"
    if iconset.exists():
        for old in iconset.glob("*.png"):
            old.unlink()
    iconset.mkdir(parents=True, exist_ok=True)
    mapping = {
        "icon_16x16.png": 16,
        "icon_16x16@2x.png": 32,
        "icon_32x32.png": 32,
        "icon_32x32@2x.png": 64,
        "icon_128x128.png": 128,
        "icon_128x128@2x.png": 256,
        "icon_256x256.png": 256,
        "icon_256x256@2x.png": 512,
        "icon_512x512.png": 512,
        "icon_512x512@2x.png": 1024,
    }
    for name, size in mapping.items():
        write_png(square_on_black(mark, size), iconset / name)


if __name__ == "__main__":
    main()
