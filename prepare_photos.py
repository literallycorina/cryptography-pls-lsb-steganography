"""Turn the 4 photos in my_photos/ into images/in6.png ... in9.png.

The photo with the most pixels becomes in9.png (the "larger" test, longest side
capped at 2000). The other three, in file-name order, become in6-in8 and are
shrunk to at most 512 on the longest side, like the paper's images.
Copies are saved as RGB PNG without metadata (no GPS location).

Usage:  python3 prepare_photos.py
"""
import os

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ROOT, "my_photos")
SMALL_MAX, LARGE_MAX = 512, 2000   # longest side in pixels


def pixel_count(path):
    with Image.open(path) as img:
        return img.size[0] * img.size[1]


def main():
    os.makedirs(SOURCE, exist_ok=True)
    names = sorted(f for f in os.listdir(SOURCE) if not f.startswith("."))
    bad = [f for f in names if not f.lower().endswith((".jpg", ".jpeg", ".png"))]
    if bad:
        raise SystemExit(f"Only JPG and PNG work; convert or remove: {', '.join(bad)}")
    if len(names) != 4:
        raise SystemExit(f"Put exactly 4 photos in my_photos/ (found {len(names)}).")

    paths = [os.path.join(SOURCE, f) for f in names]
    large = max(paths, key=pixel_count)
    ordered = [p for p in paths if p != large] + [large]
    for n, path in enumerate(ordered, start=6):
        limit = LARGE_MAX if path == large else SMALL_MAX
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")  # phone photos: apply rotation
        img.thumbnail((limit, limit))                          # shrinks only, keeps proportions
        clean = Image.new("RGB", img.size)                     # fresh image = no metadata
        clean.paste(img)
        clean.save(os.path.join(ROOT, "images", f"in{n}.png"))
        print(f"{os.path.basename(path)} -> images/in{n}.png ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
