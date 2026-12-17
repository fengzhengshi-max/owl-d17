#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

Writes one 1024x1024 PNG (at most 1 MiB) to /output/entry.png, or to
$MAKEFUN_OUTPUT_DIR/entry.png when that variable is set. The artwork
ships in this repository as asset.png: a tiny ruffled owl in a cafe
apron, one eye half-shut and mid-yawn, pouring steamed milk into an
oversized ceramic mug whose foam heart came out hilariously crooked.
"""

import os

from PIL import Image, ImageEnhance, ImageFilter

SIZE = 1024
MAX_BYTES = 1024 * 1024
HERE = os.path.dirname(os.path.abspath(__file__))


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, "entry.png")


def morning_grade(image):
    """Warm the pale watercolor toward cozy morning-cafe light.

    A gentle saturation and contrast lift makes the brown coffee and
    the white crooked heart separate at a glance, a warm channel
    balance sells the early sunlight, and a light sharpen keeps the
    owl's ruffled feathers and the milk stream crisp after resizing.
    """
    image = ImageEnhance.Color(image).enhance(1.14)
    image = ImageEnhance.Contrast(image).enhance(1.05)
    image = ImageEnhance.Brightness(image).enhance(1.01)
    red, green, blue = image.split()
    red = red.point(lambda v: min(255, int(v * 1.05)))
    blue = blue.point(lambda v: int(v * 0.94))
    image = Image.merge("RGB", (red, green, blue))
    return image.filter(ImageFilter.UnsharpMask(radius=2, percent=60))


def main():
    image = Image.open(os.path.join(HERE, "asset.png")).convert("RGB")
    if image.size != (SIZE, SIZE):
        image = image.resize((SIZE, SIZE), Image.LANCZOS)
    image = morning_grade(image)

    path = output_path()
    # Watercolor washes compress poorly as truecolor PNG, so step the
    # palette down until the file fits under the 1 MiB gate. Dithering
    # keeps the soft cafe washes from banding at 256 colors.
    for colors in (256, 192, 128, 96, 64):
        image.quantize(
            colors=colors,
            method=Image.MEDIANCUT,
            dither=Image.FLOYDSTEINBERG,
        ).save(path, optimize=True)
        if os.path.getsize(path) <= MAX_BYTES:
            break

    print(f"wrote {path}: {image.size[0]}x{image.size[1]}, "
          f"{os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
