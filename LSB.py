import hashlib
import os
import random

import numpy as np
from PIL import Image

import PLShandler as plsh

COVER_IMAGE = "images/in1.png"
STEGO_IMAGE = "images/out1.png"

# The PLS acts as a secret key, so draw it from the OS's cryptographic RNG
# instead of the default (predictable) Mersenne Twister.
_rng = random.SystemRandom()


def DataListInBit(data):
    dataBits = list(format(c, '08b') for c in bytearray(data.encode('latin-1')))
    return dataBits


def PLSgen(row, col, lenEncodedText):
    """Generate the Pixel Locator Sequence with a partial Fisher-Yates shuffle
    (Algorithm 1 in the paper): 3 * lenEncodedText distinct pixel numbers
    drawn uniformly from 0 .. row*col - 1."""
    n = row * col
    m = lenEncodedText * 3
    if m > n:
        raise ValueError(
            f"Message too long for this image: needs {m} pixels, image has {n} "
            f"(max {n // 3} encrypted characters).")
    arr = list(range(n))
    for i in range(m):
        j = _rng.randint(i, n - 1)  # randint is inclusive on both ends
        arr[i], arr[j] = arr[j], arr[i]
    pls = arr[:m]
    np.savetxt("pls.txt", np.array(pls), fmt="%d", delimiter="\t")
    return pls


def LsbEncoding(encodedText):
    # convert() guarantees exactly 3 channels (RGBA / palette images would
    # otherwise break the 3-values-per-pixel assumption below).
    img = Image.open(COVER_IMAGE).convert("RGB")
    # Note: PIL's size is (width, height), so `row` is the width and `col` is
    # the height. rr / rc are therefore the x / y coordinates for getpixel.
    [row, col] = img.size
    PLS = PLSgen(row, col, len(encodedText))
    dataBits = DataListInBit(encodedText)
    dr = 0
    for i in range(0, len(encodedText) * 3, 3):
        dc = 0
        for j in range(0, 3):
            rr = PLS[i + j] // col
            rc = PLS[i + j] % col
            rgb = img.getpixel((rr, rc))
            value = []
            for k in rgb:
                if (k % 2 == 0 and dataBits[dr][dc] == '1'):
                    if (k == 0):
                        k += 1
                    else:
                        k -= 1
                if (k % 2 == 1 and dataBits[dr][dc] == '0'):
                    k -= 1
                value.append(k)
                dc += 1
                if (dc >= 8):
                    break
            if (dc >= 8):
                value.append(rgb[2])
            newrgb = (value[0], value[1], value[2])
            img.putpixel((rr, rc), newrgb)
        dr += 1
    img.save(STEGO_IMAGE)
    plsPassword = input("Insert Password for pls encyption :")
    key = hashlib.sha256(plsPassword.encode()).digest()
    plsh.encrypt_file(key, 'pls.txt')


def _readPLS(plsPassword):
    """Decrypt pls.txt.enc and return the PLS as a list of ints.
    The decrypted plaintext only touches disk briefly and is always removed."""
    key = hashlib.sha256(plsPassword.encode()).digest()
    try:
        plsh.decrypt_file(key, 'pls.txt.enc', 'out.txt')
        with open('out.txt', 'rb') as f:
            raw = f.read()
    finally:
        if os.path.exists("out.txt"):
            os.remove("out.txt")
    try:
        # int(float(x)) also accepts PLS files written by the old code,
        # which saved the numbers in float format (e.g. 1.2e+04).
        pls = [int(float(x)) for x in raw.decode('ascii').split()]
    except (UnicodeDecodeError, ValueError):
        raise ValueError("Wrong PLS password (or corrupted pls.txt.enc).")
    if len(pls) == 0 or len(pls) % 3 != 0:
        raise ValueError("Wrong PLS password (or corrupted pls.txt.enc).")
    return pls


def LsbDecoding():
    plspassword = input("Insert Password for pls decryption :")
    pls = _readPLS(plspassword)
    stegoImage = Image.open(STEGO_IMAGE).convert("RGB")
    col = stegoImage.size[1]
    if max(pls) >= stegoImage.size[0] * col:
        raise ValueError("PLS does not match this image (wrong PLS password?).")
    decodedTextInBits = []
    for i in range(0, len(pls), 3):
        ithChar = ""
        for j in range(0, 3):
            rr = pls[i + j] // col
            rc = pls[i + j] % col
            rgb = stegoImage.getpixel((rr, rc))
            for k in rgb:
                if (k & 1):
                    ithChar += '1'
                else:
                    ithChar += '0'

        ithChar = ithChar[:-1]
        decodedTextInBits.append((ithChar))
    decodedText = ''
    for i in decodedTextInBits:
        decodedText += chr(int(i, 2))
    return decodedText
