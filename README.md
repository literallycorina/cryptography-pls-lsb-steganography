# LSB Steganography Using Pixel Locator Sequence with AES — Reproduction & Extension

**CS 4379H Cryptography, Fall 2026 — Team 10:** Corina Aragon, Alejandra Alonso Padruno, Lara Harper

This repository reproduces and extends the paper **"LSB Steganography Using Pixel Locator Sequence with AES"** by Sahil Gangurde and Krishnakant Tiwari (Second International Conference on Secure Cyber Computing and Communications, ICSCCC 2021; arXiv preprint [2012.02494](https://arxiv.org/abs/2012.02494)).

## Credit to the original authors

This repo is built on top of the authors' original implementation:
**[lostmartian/LSB-Steganography-using-Pixel-Locator-Sequence-With-AES](https://github.com/lostmartian/LSB-Steganography-using-Pixel-Locator-Sequence-With-AES)**

The PLS + AES method, the original code (`LSB.py`, `AES.py`, `main.py`, `PSNR.py`, `PLShandler.py`, `Histogram.py`), the sample images, and the paper's results all belong to the authors:

- **Sahil Gangurde**: [@lost_martian_](https://twitter.com/lost_martian_)
- **Krishnakant Tiwari**: [@Iamkkant](https://twitter.com/Iamkkant)

We fixed bugs in their code and added a sequential-LSB baseline and a comparison experiment. Everything we changed or added is listed under [Files we added or changed](#files-we-added-or-changed).

## What the paper does

Steganography hides data inside an image. Ordinary LSB steganography writes the secret bits into the least significant bits of the pixels **in order**, so anyone who suspects a message can read it back. The paper adds two layers of protection:

1. **AES** encrypts the message before it is hidden.
2. A **Pixel Locator Sequence (PLS)**, a random list of pixel positions, decides *where* each part of the message goes. The PLS is itself AES-encrypted and saved as `pls.txt.enc`, which the receiver needs in order to decode.

## Setup (once)

Requires Python 3.

```sh
git clone https://github.com/literallycorina/cryptography-pls-lsb-steganography.git
cd cryptography-pls-lsb-steganography

python3 -m venv .venv
source .venv/bin/activate          # run this again in every new terminal
pip install pillow numpy pyaes pbkdf2 pycryptodomex opencv-python matplotlib
```

## How to run

### 1. Original PLS + AES method (`main.py`)

Values we used for testing (the test message is from the paper):

| Prompt | Value |
|---|---|
| Message | `This secret message has to be embedded into the image` |
| Password | `pw1` |
| PLS password | `plspw` |

```sh
python3 main.py     # choose E, then enter message, password, PLS password
                    #   -> writes images/out1.png and pls.txt.enc
python3 main.py     # choose D, then enter PLS password, password
                    #   -> prints the hidden message
```

`main.py` always uses `images/in1.png`. To test another image, first run `cp images/in3.png images/in1.png` (or `in4`, `in5`).

### 2. Reproduce the paper's Table I (`PSNR.py`)

```sh
git checkout images/in1.png images/out1.png   # make sure the authors' images are in place
python3 PSNR.py
```

### 3. Sequential LSB + AES, no PLS (`main_sequential.py`)

```sh
python3 main_sequential.py   # choose E, then image number (1, 3, 4, 5), message, password
python3 main_sequential.py   # choose D, then the same image number, password
```

This writes `images/seq_outN.png` and never touches the authors' files. Don't commit the `seq_out*.png` files.

### 4. PLS vs sequential comparison (`experiments.py`)

```sh
python3 experiments.py
```

This prints image quality (MSE/PSNR next to Table I) and the overhead of `pls.txt.enc`, then saves `results/quality.csv`, `results/overhead.csv` and `results/changes_imageN.png`. It doesn't modify anything in `images/`. Our conclusion is written at the bottom of the file.

### Restore after testing (do this before committing)

```sh
git checkout images/in1.png images/out1.png
rm -f pls.txt.enc
```

## What works and what doesn't

**Works**
- Encoding and decoding with PLS + AES (`main.py`) on images 1, 3, 4 and 5, including non-ASCII messages (e.g. `café ✓`).
- Wrong passwords give a clear error and leave `pls.txt.enc` in place, so you can retry.
- Messages too long for the image are rejected before anything is written.
- `PSNR.py` reproduces the paper's Table I within 0.3 dB when run on the authors' own `out*.png` files.
- Sequential LSB + AES (`main_sequential.py`) and the full comparison (`experiments.py`).

**Doesn't work / limitations**
- **Image 2 is missing from Table I:** the authors' repo has no `out2.png`, so `PSNR.py` skips it.
- **Our PSNR doesn't match the paper's:** embedding the paper's message ourselves gives about 73–81 dB, not the paper's 44–48 dB. Only the authors' own `out*.png` files reproduce their numbers, and we can't tell how those files were made.
- **PLS results vary between runs:** the PLS is random, so MSE/PSNR change slightly each time.
- **`main.py` only reads `images/in1.png`:** other images have to be copied over it, as described above.
- **The receiver needs `pls.txt.enc` as well as the image:** this is part of the paper's design, not a bug, but it is extra data that has to be sent.

## Files we added or changed

| File | What it is |
|---|---|
| `LSB.py`, `AES.py`, `main.py`, `PSNR.py` | Authors' code with our bug fixes (see AI_AUDIT rows 4-7) |
| `SequentialLSB.py` | Sequential LSB (no PLS), using the same embedding rule as `LSB.py` |
| `main_sequential.py` | Prompts for sequential LSB + AES |
| `experiments.py` | Runs both methods and compares them |
| `results/` | Output of `experiments.py` |
| `AI_AUDIT.md` | Log of every AI output we relied on and how we verified it |

Unchanged from the authors: `PLShandler.py`, `Histogram.py`, `Sequential LSB/`, `original photos/`, `Staganalysis Report.csv` (their steganalysis results), and `images/` (except our `seq_out1.png`).

## References

### Prior work (foundation for the paper)

S. M. Masud Karim, M. S. Rahman and M. I. Hossain, "A new approach for LSB based image steganography using secret key," *14th International Conference on Computer and Information Technology (ICCIT 2011)*, Dhaka, 2011, pp. 286–291.
DOI: [10.1109/ICCITechn.2011.6164800](https://doi.org/10.1109/ICCITechn.2011.6164800)

The paper cites this work (its reference [2]), and it is the closest earlier approach: it also uses a secret key to decide how data is placed in the LSBs instead of plain sequential embedding. The paper extends that idea with a randomly generated PLS that is itself encrypted with AES.

### Contemporary work (builds on the paper)

Saralya Roy and Md. Moinul Islam, "A Hybrid Secured Approach Combining LSB Steganography and AES Using Mosaic Images for Ensuring Data Security," *SN Computer Science*, vol. 3, art. 153, 2022.
DOI: [10.1007/s42979-022-01046-8](https://doi.org/10.1007/s42979-022-01046-8)

This paper cites the PLS approach (its reference [40]) as an example of combining random data distribution with AES-encrypted LSB embedding, and proposes a different improvement based on mosaic cover images.

## Notes for contributors

- Push to `origin` (our repo), never to `upstream` (the authors' repo).
