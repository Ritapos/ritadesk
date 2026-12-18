#!/usr/bin/env python3
"""Package the supplied transparent RitaDesk icon and wordmark for desktop."""

import argparse
from pathlib import Path
from shutil import copyfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("icon", type=Path)
    parser.add_argument("wordmark", type=Path)
    args = parser.parse_args()
    with Image.open(args.icon) as source:
        icon = source.convert("RGBA")
    if icon.width != icon.height or icon.getchannel("A").getextrema() != (0, 255):
        parser.error("The desktop icon must be square with a transparent background.")

    def resized(size: int) -> Image.Image:
        return icon.resize((size, size), Image.Resampling.LANCZOS)

    for name, size in (
        ("res/icon.png", 1024),
        ("res/mac-icon.png", 1024),
        ("res/32x32.png", 32),
        ("res/128x128.png", 128),
        ("res/128x128@2x.png", 256),
        ("res/mac-tray-dark-x2.png", 36),
        ("flutter/assets/icon.png", 256),
    ):
        resized(size).save(ROOT / name)

    for name in ("logo.png", "logo_light.png", "logo_dark.png"):
        copyfile(args.wordmark, ROOT / "flutter/assets" / name)

    ico = ROOT / "res/icon.ico"
    resized(256).save(ico, sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
    copyfile(ico, ROOT / "flutter/windows/runner/resources/app_icon.ico")
    resized(32).save(ROOT / "res/tray-icon.ico", sizes=[(16, 16), (32, 32)])
    resized(1024).save(ROOT / "flutter/macos/Runner/AppIcon.icns", format="ICNS")


if __name__ == "__main__":
    main()
