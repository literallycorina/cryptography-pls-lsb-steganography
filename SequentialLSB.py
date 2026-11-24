"""Sequential LSB steganography (no PLS), for comparison with the PLS method.

Uses the same embedding rule as LSB.py so that pixel order is the only
difference between the two methods:
  - each byte of the (AES-encrypted, hex) text goes into 3 pixels = 9 colour values
  - values 1-8 carry the byte's bits: odd = 1, even = 0
  - pixels are used in reading order: left to right, top to bottom

Without a PLS the receiver doesn't know the message length, so the 9th colour
value is a stop flag: even = more bytes follow, odd = this was the last byte
(the same convention as the authors' "Sequential LSB/LSB.py").
"""
from PIL import Image


def _set_parity(value, bit):
    """Make value odd for bit 1, even for bit 0 (same rule as LSB.py)."""
    if value % 2 == 0 and bit == 1:
        return 1 if value == 0 else value - 1
    if value % 2 == 1 and bit == 0:
        return value - 1
    return value


def _triad(n, width):
    """(x, y) coordinates of the 3 pixels that hold byte number n."""
    return [((n * 3 + j) % width, (n * 3 + j) // width) for j in range(3)]


def encode(cover_path, stego_path, text):
    img = Image.open(cover_path).convert("RGB")
    width, height = img.size
    data = text.encode("latin-1")
    if len(data) == 0:
        raise ValueError("Message is empty.")
    if len(data) * 3 > width * height:
        raise ValueError(
            f"Message too long for this image: needs {len(data) * 3} pixels, "
            f"image has {width * height} (max {width * height // 3} encrypted characters).")

    pixels = img.load()
    for n, byte in enumerate(data):
        bits = [int(b) for b in format(byte, "08b")]
        bits.append(1 if n == len(data) - 1 else 0)  # 9th value: stop flag
        coords = _triad(n, width)
        values = [v for xy in coords for v in pixels[xy]]
        values = [_set_parity(v, b) for v, b in zip(values, bits)]
        for j, xy in enumerate(coords):
            pixels[xy] = tuple(values[3 * j:3 * j + 3])
    img.save(stego_path)


def decode(stego_path):
    img = Image.open(stego_path).convert("RGB")
    width, height = img.size
    pixels = img.load()
    data = bytearray()
    for n in range(width * height // 3):
        values = [v for xy in _triad(n, width) for v in pixels[xy]]
        data.append(int("".join(str(v & 1) for v in values[:8]), 2))
        if values[8] & 1:  # stop flag set: last byte
            return data.decode("latin-1")
    raise ValueError("No end-of-message marker found (not a sequential stego image?).")
