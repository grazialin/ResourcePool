"""Generate a simple `.icns` icon for ResourcePool.

Outputs: tools/app/icon.icns (and a tools/app/icon.iconset/ working dir).
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ICONSET = HERE / "icon.iconset"
ICNS = HERE / "icon.icns"

# macOS .icns sizes (regular and @2x)
SIZES = [
    (16, "icon_16x16.png"),
    (32, "icon_16x16@2x.png"),
    (32, "icon_32x32.png"),
    (64, "icon_32x32@2x.png"),
    (128, "icon_128x128.png"),
    (256, "icon_128x128@2x.png"),
    (256, "icon_256x256.png"),
    (512, "icon_256x256@2x.png"),
    (512, "icon_512x512.png"),
    (1024, "icon_512x512@2x.png"),
]


def _draw_icon(size: int) -> Image.Image:
    """Generate one icon at the given size — warm cream background, terracotta 'RP' monogram."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded square background — macOS icon style is ~22% corner radius
    radius = int(size * 0.22)
    draw.rounded_rectangle(
        [(0, 0), (size - 1, size - 1)],
        radius=radius,
        fill=(244, 241, 234, 255),
    )

    # Inner border for subtle depth
    border = max(1, size // 256)
    draw.rounded_rectangle(
        [(border, border), (size - 1 - border, size - 1 - border)],
        radius=radius - border,
        outline=(0, 0, 0, 18),
        width=border,
    )

    # Bottom-right "RP" monogram
    text = "RP"
    font_size = int(size * 0.42)
    font = _load_font(font_size)

    # Approximate text bbox (Pillow ≥ 10 uses textbbox)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (size - tw) / 2 - bbox[0]
    y = (size - th) / 2 - bbox[1]
    # Slight optical center adjustment
    y -= size * 0.03

    draw.text((x, y), text, font=font, fill=(184, 106, 48, 255))

    return img


def _load_font(font_size: int) -> ImageFont.FreeTypeFont:
    """Try a serif first, fall back to anything available."""
    candidates = [
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, font_size)
            except OSError:
                continue
    return ImageFont.load_default()


def main():
    if ICONSET.exists():
        shutil.rmtree(ICONSET)
    ICONSET.mkdir()

    # Generate each size
    written = set()
    for size, name in SIZES:
        # Cache: same size, same image — only render unique sizes
        if size not in written:
            img = _draw_icon(size)
            written.add(size)
        else:
            img = _draw_icon(size)
        img.save(ICONSET / name, "PNG")

    # Convert iconset → .icns via macOS iconutil
    result = subprocess.run(
        ["iconutil", "-c", "icns", str(ICONSET), "-o", str(ICNS)],
        capture_output=True,
    )
    if result.returncode != 0:
        raise SystemExit(f"iconutil failed: {result.stderr.decode()}")

    # Cleanup the iconset dir, keep only the .icns
    shutil.rmtree(ICONSET)
    print(f"✓ wrote {ICNS}")


if __name__ == "__main__":
    main()
