"""Compare PLS + AES (the paper's method) with sequential LSB + AES.

Runs both methods on the same images with the paper's test message and prints:
  1. Image quality: MSE / PSNR for each method next to the paper's Table I
  2. Overhead: size of the encrypted PLS file the PLS method must send,
     vs. 0 extra bytes for sequential
It also saves (without printing):
  3. Where the changes are: a difference image per test image
     (white = pixel changed) to results/changes_imageN.png

Usage:  python3 experiments.py
Nothing in images/ is modified; all work happens in a temporary folder.
The PLS is random, so PLS numbers vary slightly from run to run.

How the files fit together:
  AES.py            -> encrypt()/decrypt(): AES-256 (CTR mode) on the message, output as hex
  LSB.py            -> LsbEncoding()/LsbDecoding(): the paper's PLS method (unmodified here)
  PLShandler.py     -> used by LSB.py to AES-encrypt the PLS into pls.txt.enc
  SequentialLSB.py  -> encode()/decode(): same embedding rule, pixels in order, no PLS
  experiments.py    -> this file: runs both, measures, and writes results/
"""
import csv                                # writes the results tables as .csv files
import math                               # log10 / sqrt for the PSNR formula
import os                                 # file paths, file sizes, changing folders
import tempfile                           # throwaway folder so nothing in the repo is touched
from unittest.mock import patch           # feeds the PLS password to LSB.py's input() prompts

import numpy as np                        # pixel arrays for MSE and the change maps
from PIL import Image                     # opening / creating images

import AES as Cipher                      # AES.py: message encryption (both methods use it)
import LSB                                # LSB.py: PLS method from the paper
import SequentialLSB as seq               # SequentialLSB.py: sequential method (no PLS)

# ---------------------------------------------------------------------------
# Settings: change these to run a different experiment
# ---------------------------------------------------------------------------
MESSAGE = "This secret message has to be embedded into the image"  # paper, Section VII
PASSWORD = "pw1"          # AES password for the message (both methods)
PLS_PASSWORD = "plspw"    # second password, only the PLS method uses it (for pls.txt.enc)
IMAGES = [1, 3, 4, 5]     # which images/in<N>.png to test; Image2 skipped (add 2 here to include it)

# Table I from the paper: image -> (MSE, PSNR). Used only for comparison in the output.
PAPER = {1: (1.68467, 45.86564), 2: (2.27218, 44.56635), 3: (0.95186, 48.34506),
         4: (1.19884, 47.34317), 5: (2.24326, 44.62198)}

ROOT = os.path.dirname(os.path.abspath(__file__))   # project folder (where this file lives)
RESULTS = os.path.join(ROOT, "results")             # output folder: CSVs + change maps


# ---------------------------------------------------------------------------
# Measurements
# ---------------------------------------------------------------------------
def mse_psnr(cover_path, stego_path):
    """Return (MSE, PSNR in dB, number of colour values changed) between two images.

    Same formulas as the paper (equations 2 and 3) and the fixed PSNR.py:
    pixels are converted to float first so the subtraction can't wrap around.
    """
    a = np.asarray(Image.open(cover_path).convert("RGB"), dtype=float)   # original image
    b = np.asarray(Image.open(stego_path).convert("RGB"), dtype=float)   # image with message
    mse = np.mean((a - b) ** 2)                                          # average squared error
    psnr = 100.0 if mse == 0 else 20 * math.log10(255.0 / math.sqrt(mse))  # 100 = identical images
    changed = int(np.count_nonzero(a != b))                              # how many R/G/B values moved
    return mse, psnr, changed


def change_map(cover_path, stego_path):
    """Black image with every changed pixel in white."""
    a = np.asarray(Image.open(cover_path).convert("RGB"), dtype=int)
    b = np.asarray(Image.open(stego_path).convert("RGB"), dtype=int)
    changed = np.any(a != b, axis=2)        # True where any of R, G, B differs
    return Image.fromarray(np.where(changed, 255, 0).astype(np.uint8))


def save_side_by_side(pls_map, seq_map, path):
    """PLS map on the left, sequential map on the right, grey gap between."""
    w, h = pls_map.size
    gap = 10                                         # width of the grey divider, in pixels
    out = Image.new("L", (2 * w + gap, h), 128)      # "L" = greyscale; 128 = grey background
    out.paste(pls_map, (0, 0))                       # left half: PLS
    out.paste(seq_map, (w + gap, 0))                 # right half: sequential
    out.save(path)


# ---------------------------------------------------------------------------
# Running each method
# ---------------------------------------------------------------------------
def run_pls(cover, tmp, ciphertext):
    """Encode + decode with the unmodified LSB.py, inside tmp.

    Returns (stego image path, size of pls.txt.enc in bytes).
    """
    stego = os.path.join(tmp, "pls_out.png")
    # LSB.py reads its image paths from these two module variables; point them at
    # this run's cover image and a temp output, so images/out1.png is never touched.
    LSB.COVER_IMAGE, LSB.STEGO_IMAGE = cover, stego
    # LSB.py asks for the PLS password with input(); patch answers it automatically.
    with patch("builtins.input", return_value=PLS_PASSWORD):
        LSB.LsbEncoding(ciphertext)                      # writes stego image + pls.txt.enc
        pls_enc_bytes = os.path.getsize("pls.txt.enc")   # the extra file PLS must send
        decoded = LSB.LsbDecoding()                      # read the hidden hex back out
    # Check the full round trip: decrypted text must equal the original message
    assert Cipher.decrypt(decoded, PASSWORD) == MESSAGE, "PLS round trip failed"
    return stego, pls_enc_bytes


def run_sequential(cover, tmp, ciphertext):
    """Encode + decode with SequentialLSB.py. Returns the stego image path."""
    stego = os.path.join(tmp, "seq_out.png")
    seq.encode(cover, stego, ciphertext)                 # no PLS, no second password
    assert Cipher.decrypt(seq.decode(stego), PASSWORD) == MESSAGE, "Sequential round trip failed"
    return stego


# ---------------------------------------------------------------------------
# Main experiment
# ---------------------------------------------------------------------------
def main():
    os.makedirs(RESULTS, exist_ok=True)                  # create results/ if it doesn't exist

    # Encrypt once, so both methods hide exactly the same ciphertext (fair comparison)
    ciphertext = Cipher.encrypt(MESSAGE, PASSWORD)
    print(f"Message:   {MESSAGE!r} ({len(MESSAGE)} characters)")
    # Each hex character is stored as one byte in 3 pixels (Np = 3 x Nenc, paper eq. 1)
    print(f"Embedded:  AES ciphertext as hex, {len(ciphertext)} characters "
          f"-> {len(ciphertext) * 3} pixels per method\n")

    quality, overhead = [], []       # rows for table 1 (quality) and table 2 (overhead)
    start_dir = os.getcwd()          # remember where we started, to come back after each run
    for n in IMAGES:
        cover = os.path.join(ROOT, "images", f"in{n}.png")   # original image, read-only
        w, h = Image.open(cover).size
        # Temp folder is deleted automatically at the end of the "with" block
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)  # LSB.py writes pls.txt / pls.txt.enc to the current folder
            try:
                pls_stego, pls_bytes = run_pls(cover, tmp, ciphertext)
                seq_stego = run_sequential(cover, tmp, ciphertext)
            finally:
                os.chdir(start_dir)  # always go back, even if a run fails
            # Measure both stego images against the same original (must happen
            # inside the "with", before the temp folder is deleted)
            pls_mse, pls_psnr, pls_changed = mse_psnr(cover, pls_stego)
            seq_mse, seq_psnr, seq_changed = mse_psnr(cover, seq_stego)
            # Section 3: save the change map (left PLS, right sequential)
            map_path = os.path.join(RESULTS, f"changes_image{n}.png")
            save_side_by_side(change_map(cover, pls_stego), change_map(cover, seq_stego), map_path)

        # Collect one row per image for each table
        quality.append([f"Image{n}", f"{w}x{h}", PAPER[n][0], PAPER[n][1],
                        pls_mse, pls_psnr, seq_mse, seq_psnr])
        # Sequential's extra file is always 0 bytes: its stop flags live inside the image
        overhead.append([f"Image{n}", len(ciphertext), len(ciphertext) * 3,
                         pls_changed, seq_changed, pls_bytes, 0])

    # 1. Image quality: higher PSNR / lower MSE = less visible change
    print("1. IMAGE QUALITY (paper's Table I vs. our runs)")
    print(f"{'Image':<8}{'Size':<10}{'Paper MSE':>11}{'Paper PSNR':>12}"
          f"{'PLS MSE':>11}{'PLS PSNR':>10}{'Seq MSE':>11}{'Seq PSNR':>10}")
    print("----------------------------------------------------------------------------------------------")
    for r in quality:
        print(f"{r[0]:<8}{r[1]:<10}{r[2]:>11.5f}{r[3]:>12.2f}"
              f"{r[4]:>11.5f}{r[5]:>10.2f}{r[6]:>11.5f}{r[7]:>10.2f}")

    # 2. Overhead: what each method costs beyond the stego image itself
    #    "values chg" = R/G/B values changed; "pls.txt.enc" = extra file PLS must send
    print("\n2. OVERHEAD")
    print(f"{'Image':<8}{'Hex chars':>10}{'Pixels':>8}{'PLS values chg':>16}"
          f"{'Seq values chg':>16}{'pls.txt.enc':>13}{'Seq extra':>11}")
    print("----------------------------------------------------------------------------------------------")
    for r in overhead:
        print(f"{r[0]:<8}{r[1]:>10}{r[2]:>8}{r[3]:>16}{r[4]:>16}{r[5]:>8} bytes{r[6]:>6} bytes")

    # Save both tables to results/ (open in Excel / Google Sheets)
    with open(os.path.join(RESULTS, "quality.csv"), "w", newline="") as f:
        csv.writer(f).writerows([["Image", "Size", "Paper MSE", "Paper PSNR (dB)", "PLS MSE",
                                  "PLS PSNR (dB)", "Sequential MSE", "Sequential PSNR (dB)"]] + quality)
    with open(os.path.join(RESULTS, "overhead.csv"), "w", newline="") as f:
        csv.writer(f).writerows([["Image", "Hex chars embedded", "Pixels used",
                                  "PLS colour values changed", "Sequential colour values changed",
                                  "pls.txt.enc size (bytes)", "Sequential extra file (bytes)"]] + overhead)
    print(f"\nTables also saved to {os.path.relpath(RESULTS, start_dir)}/quality.csv and overhead.csv")


"""Conclusion (PLS numbers vary slightly each run):

1. Image quality: both methods score about 73-81 dB, far above the paper's 44.6-48.4 dB.
   Sequential is ~0.2-0.8 dB lower because of its stop flags. Table I only matches the
   authors' own out*.png files, not the method run with the paper's message.

2. Overhead: to hide a 106-byte encrypted message, PLS has to send roughly another 2 KB
   (pls.txt.enc), about 18-20 times the size of the message. Sequential needs 0 extra bytes.

3. Where the changes are: PLS scatters them across the image; sequential puts them in
   a strip at the top, so its secrecy rests on AES alone.

Overall: PLS adds location secrecy at no cost in image quality, but at a large storage cost.
"""

if __name__ == "__main__":
    main()
