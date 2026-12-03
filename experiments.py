"""Compare PLS + AES (the paper's method) with sequential LSB + AES.

Runs both methods on the same images (the paper's plus our own photos) and prints:
  1. Image quality: MSE / PSNR for each method next to the paper's Table I
  2. Overhead: size of the encrypted PLS file the PLS method must send,
     vs. 0 extra bytes for sequential
It also saves (without printing):
  3. Where the changes are: a difference image per test image
     (white = pixel changed) to results/changes_imageN.png
Then it prints:
  4. Message length: PSNR for the paper's message, a long funny message, and the
     long message repeated 10 times (also saved as a graph)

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
# Which images/in<N>.png to test. 1-5 are the paper's (Image2 skipped; add 2 here to include it).
# 6-9 are our own photos, made by prepare_photos.py (9 is the larger one).
IMAGES = [1, 3, 4, 5, 6, 7, 8, 9]

# Long message for the message-length test (section 4)
LONG_MESSAGE = (
    "Dear Agent Whiskers, the mission to steal the Thanksgiving turkey has failed because the dog "
    "wanted belly rubs in the middle of the getaway. Our backup plan was to blame the toddler, but "
    "the toddler has hired a lawyer and is refusing to answer questions without a juice box. The "
    "goldfish saw everything, although luckily it forgot everything three seconds later. Please send "
    "more catnip, a fake mustache, and the password to the good Wi-Fi. This message will "
    "self-destruct as soon as I figure out how to work the can opener.")

# Section 4 tests these: (label, message). The first must stay the paper's message,
# because sections 1-3 report that run.
MESSAGES = [("paper", MESSAGE), ("long", LONG_MESSAGE),
            ("long x10", " ".join([LONG_MESSAGE] * 10))]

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


def save_length_graph(rows, path):
    """One small panel per image: PSNR against message length, PLS and sequential."""
    import matplotlib
    matplotlib.use("Agg")                            # draw to a file, no window needed
    import matplotlib.pyplot as plt

    names = list(dict.fromkeys(r[0] for r in rows))  # image names, in order
    cols = 4
    n_rows = math.ceil(len(names) / cols)
    fig, axes = plt.subplots(n_rows, cols, figsize=(12, 3 * n_rows + 0.8),
                             sharex=True, sharey=True, squeeze=False)
    for ax, name in zip(axes.flat, names):
        mine = [r for r in rows if r[0] == name]
        x = [r[3] for r in mine]
        ax.plot(x, [r[6] for r in mine], color="#2a78d6", marker="o", lw=2, label="PLS")
        ax.plot(x, [r[7] for r in mine], color="#eb6834", marker="s", lw=2, ls="--", label="Sequential")
        ax.set_title(f"{name} ({mine[0][1]})", fontsize=10)
        ax.set_xscale("log")
        ax.grid(color="#e5e5e5")
        ax.spines[["top", "right"]].set_visible(False)
    for ax in axes.flat[len(names):]:
        ax.set_visible(False)
    fig.suptitle("PSNR drops as the hidden message gets longer")
    fig.supxlabel("Message length (characters, log scale)")
    fig.supylabel("PSNR (dB)")
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Running each method
# ---------------------------------------------------------------------------
def run_pls(cover, tmp, ciphertext, message):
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
    assert Cipher.decrypt(decoded, PASSWORD) == message, "PLS round trip failed"
    return stego, pls_enc_bytes


def run_sequential(cover, tmp, ciphertext, message):
    """Encode + decode with SequentialLSB.py. Returns the stego image path."""
    stego = os.path.join(tmp, "seq_out.png")
    seq.encode(cover, stego, ciphertext)                 # no PLS, no second password
    assert Cipher.decrypt(seq.decode(stego), PASSWORD) == message, "Sequential round trip failed"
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
    lengths = []                     # rows for table 4 (message length)
    # Encrypt each length once, so every image and both methods hide the same ciphertext
    tests = [(label, msg, Cipher.encrypt(msg, PASSWORD)) for label, msg in MESSAGES]
    start_dir = os.getcwd()          # remember where we started, to come back after each run
    for n in IMAGES:
        cover = os.path.join(ROOT, "images", f"in{n}.png")   # original image, read-only
        if not os.path.exists(cover):
            print(f"Skipping Image{n}: images/in{n}.png not found (run prepare_photos.py)\n")
            continue
        w, h = Image.open(cover).size
        paper_mse, paper_psnr = PAPER.get(n, ("", ""))       # our photos have no paper result
        for t, (label, msg, cipher) in enumerate(tests):
            if len(cipher) * 3 > w * h:
                print(f"Skipping {label!r} on Image{n}: message too long for {w}x{h}\n")
                continue
            # Temp folder is deleted automatically at the end of the "with" block
            with tempfile.TemporaryDirectory() as tmp:
                os.chdir(tmp)  # LSB.py writes pls.txt / pls.txt.enc to the current folder
                try:
                    pls_stego, pls_bytes = run_pls(cover, tmp, cipher, msg)
                    seq_stego = run_sequential(cover, tmp, cipher, msg)
                finally:
                    os.chdir(start_dir)  # always go back, even if a run fails
                # Measure both stego images against the same original (must happen
                # inside the "with", before the temp folder is deleted)
                pls_mse, pls_psnr, pls_changed = mse_psnr(cover, pls_stego)
                seq_mse, seq_psnr, seq_changed = mse_psnr(cover, seq_stego)
                if t == 0:
                    # Section 3: save the change map (left PLS, right sequential)
                    map_path = os.path.join(RESULTS, f"changes_image{n}.png")
                    save_side_by_side(change_map(cover, pls_stego),
                                      change_map(cover, seq_stego), map_path)
            if t == 0:  # tables 1 and 2 report the paper's message
                quality.append([f"Image{n}", f"{w}x{h}", paper_mse, paper_psnr,
                                pls_mse, pls_psnr, seq_mse, seq_psnr])
                # Sequential's extra file is always 0 bytes: its stop flags live inside the image
                overhead.append([f"Image{n}", len(cipher), len(cipher) * 3,
                                 pls_changed, seq_changed, pls_bytes, 0])
            lengths.append([f"Image{n}", f"{w}x{h}", label, len(msg), len(cipher) * 3,
                            100 * len(cipher) * 3 / (w * h), pls_psnr, seq_psnr, pls_bytes])

    # 1. Image quality: higher PSNR / lower MSE = less visible change
    print("1. IMAGE QUALITY (paper's Table I vs. our runs)")
    print(f"{'Image':<8}{'Size':<10}{'Paper MSE':>11}{'Paper PSNR':>12}"
          f"{'PLS MSE':>11}{'PLS PSNR':>10}{'Seq MSE':>11}{'Seq PSNR':>10}")
    print("----------------------------------------------------------------------------------------------")
    for r in quality:
        paper = f"{r[2]:>11.5f}{r[3]:>12.2f}" if r[2] != "" else f"{'-':>11}{'-':>12}"
        print(f"{r[0]:<8}{r[1]:<10}{paper}"
              f"{r[4]:>11.5f}{r[5]:>10.2f}{r[6]:>11.5f}{r[7]:>10.2f}")

    # 2. Overhead: what each method costs beyond the stego image itself
    #    "values chg" = R/G/B values changed; "pls.txt.enc" = extra file PLS must send
    print("\n2. OVERHEAD")
    print(f"{'Image':<8}{'Hex chars':>10}{'Pixels':>8}{'PLS values chg':>16}"
          f"{'Seq values chg':>16}{'pls.txt.enc':>13}{'Seq extra':>11}")
    print("----------------------------------------------------------------------------------------------")
    for r in overhead:
        print(f"{r[0]:<8}{r[1]:>10}{r[2]:>8}{r[3]:>16}{r[4]:>16}{r[5]:>8} bytes{r[6]:>6} bytes")

    # 4. Message length: more hidden text = more changed pixels = lower PSNR
    print("\n4. PSNR vs. MESSAGE LENGTH")
    print(f"{'Image':<8}{'Size':<11}{'Message':<10}{'Chars':>7}{'Pixels':>8}{'% used':>8}"
          f"{'PLS PSNR':>10}{'Seq PSNR':>10}{'pls.txt.enc':>13}")
    print("----------------------------------------------------------------------------------------------")
    for r in lengths:
        print(f"{r[0]:<8}{r[1]:<11}{r[2]:<10}{r[3]:>7}{r[4]:>8}{r[5]:>8.2f}"
              f"{r[6]:>10.2f}{r[7]:>10.2f}{r[8]:>13}")
    save_length_graph(lengths, os.path.join(RESULTS, "psnr_vs_length.png"))
    with open(os.path.join(RESULTS, "message_length.csv"), "w", newline="") as f:
        csv.writer(f).writerows([["Image", "Size", "Message", "Characters", "Pixels used",
                                  "% of pixels used", "PLS PSNR (dB)", "Sequential PSNR (dB)",
                                  "pls.txt.enc size (bytes)"]] + lengths)

    # Save tables 1 and 2 to results/ (open in Excel / Google Sheets)
    with open(os.path.join(RESULTS, "quality.csv"), "w", newline="") as f:
        csv.writer(f).writerows([["Image", "Size", "Paper MSE", "Paper PSNR (dB)", "PLS MSE",
                                  "PLS PSNR (dB)", "Sequential MSE", "Sequential PSNR (dB)"]] + quality)
    with open(os.path.join(RESULTS, "overhead.csv"), "w", newline="") as f:
        csv.writer(f).writerows([["Image", "Hex chars embedded", "Pixels used",
                                  "PLS colour values changed", "Sequential colour values changed",
                                  "pls.txt.enc size (bytes)", "Sequential extra file (bytes)"]] + overhead)
    print(f"\nTables also saved to {os.path.relpath(RESULTS, start_dir)}/quality.csv, overhead.csv "
          "and message_length.csv; graph in psnr_vs_length.png")


"""Conclusion (PLS numbers vary slightly each run):

1. Image quality: both methods score about 73-84 dB, far above the paper's 44.6-48.4 dB.
   Sequential is usually ~0.1-0.8 dB lower because of its stop flags. Table I only matches the
   authors' own out*.png files, not the method run with the paper's message.

2. Overhead: to hide a 106-byte encrypted message, PLS has to send roughly another 2 KB
   (pls.txt.enc), about 17-21 times the size of the message. Sequential needs 0 extra bytes.

3. Where the changes are: PLS scatters them across the image; sequential puts them in
   a strip at the top, so its secrecy rests on AES alone.

4. Message length (images 1, 3-9): about 10x more text lowers PSNR by about 10 dB for
   both methods. PLS usually stays ~0.1-0.8 dB above sequential, but not always: in one
   run, sequential won on Image1 with the short message (73.44 vs. 73.36 dB). PLS picks
   random pixels, so close results can flip between runs. pls.txt.enc also grows with the
   message: from ~2 KB (53 characters) to ~182-213 KB (5249 characters).
   All three messages fit in all 8 images.
   Bigger images score higher: Image9 (800x600) has the best PSNR at every length.

Overall: PLS adds location secrecy at no cost in image quality, but at a large storage cost.
"""

if __name__ == "__main__":
    main()
