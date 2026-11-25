# Improved LSB Steganography 
> Improvised LSB Steganography technique using Pixel Locator Sequence with AES

This is the implementation of our research paper based on <b>LSB Steganography</b> submitted at [Second International Conference on Cyber Computing and Communications](https://www.nitj.ac.in/icsccc2021/) arxiv preprint : [2012.02494](https://arxiv.org/abs/2012.02494).

## Development Setup

The following modules must be installed before running this system:

```sh
pip3 install Pillow pyaes hashlib numpy Cryptodome pbkdf2 binascii
git clone https://github.com/lostmartian/Improved-LSB-Steganography.git
python3 main.py
```
## What is it all about ?

Image steganography is the art of hiding data into images. Secret data such as messages, audio, images can be hidden inside the cover image. This is mainly achieved by hiding the data into the LSB(Least Significant Bit) of the image pixels. To improve the security of steganography, we studied data encryption with AES(Advanced Encryption Standard) and LSB based data hiding technique with advanced user-defined encrypted data distribution in pixels other than the common linear computational method of storing data in a linear form. The pixel locater sequence will contain the location of the data(in form of pixel numbers) to be encrypted/decrypted which is further encrypted with AES thus providing double encryption for data and its location stored over pixels. Steganography has many applications such as medical, military, copyright information, etc.

<p align="center">
  <img width="250" height="300" src="images/sample_cmd/encryption.PNG">
  <br>
  Encrytion Procedure
</p>

<p align="center">
  <img width="250" height="300" src="images/sample_cmd/decryption.PNG">
  <br>
  Decryption Procedure
</p>

## Creators

<b>Sahil Gangurde</b> – [@lost_martian_](https://twitter.com/lost_martian_) – sahilgangurde08@gmail.com
<br>
<b>Krishnakant Tiwari</b> – [@Iamkkant](https://twitter.com/Iamkkant) – kkant5401@gmail.com

## Contributing

1. Fork it
2. Create your feature branch (`git checkout -b feature/fooBar`)
3. Commit your changes (`git commit -am 'Add some fooBar'`)
4. Push to the branch (`git push origin feature/fooBar`)
5. Create a new Pull Request
-------------------------------------------------------------------------------------------------------------
UPDATE: how to run our version

### Setup (once)
```sh
python3 -m venv .venv
source .venv/bin/activate          # run this in every new terminal
pip install pillow numpy pyaes pbkdf2 pycryptodomex opencv-python matplotlib
```

### Original PLS + AES (`main.py`)
Test message from the paper: `This secret message has to be embedded into the image`
Password used: pw1
Password for PLS: plspw
```sh
python3 main.py     # E -> message -> password -> PLS password  (writes images/out1.png + pls.txt.enc)
python3 main.py     # D -> PLS password -> password              (prints the message)
```
To test Image 3/4/5, first run `cp images/in3.png images/in1.png` (or in4/in5).

### Reproduce the paper's Table I
```sh
git checkout images/in1.png images/out1.png   # make sure the authors' images are in place
python3 PSNR.py                               # Image2 is skipped (out2.png missing)
```

### Restore after testing (always do this before committing)
```sh
git checkout images/in1.png images/out1.png
rm -f pls.txt.enc
```

### Sequential LSB + AES, no PLS (`main_sequential.py`)
```sh
python3 main_sequential.py   # E -> image number (1,3,4,5) -> message -> password
python3 main_sequential.py   # D -> same image number -> password
```
Writes `images/seq_outN.png`, so nothing needs restoring (don't commit these files).

### PLS vs sequential comparison (`experiments.py`)
```sh
python3 experiments.py
```
Prints image quality (MSE/PSNR vs Table I) and overhead (pls.txt.enc size), and saves
`results/quality.csv`, `results/overhead.csv` and `results/changes_imageN.png`.
Doesn't modify anything in `images/`. Conclusion is at the bottom of the file.

### Files we added or changed
| File | What it is |
|---|---|
| `LSB.py`, `AES.py`, `main.py`, `PSNR.py` | Authors' code with bug fixes (see AI_AUDIT rows 3-6) |
| `SequentialLSB.py` | Sequential LSB (no PLS), same embedding rule |
| `main_sequential.py` | Prompts for sequential + AES |
| `experiments.py` | Runs both methods and compares them |
| `AI_AUDIT.md` | AI use log |

### Notes
- Our PSNR for the paper's message is ~73-81 dB, not the paper's 44-48 dB: Table I only matches the authors' own `out*.png` files.
- PLS results vary slightly per run (the PLS is random).
- Push to `origin` (our repo), never `upstream` (the authors' repo).

### Reference to prior work
```sh
S. M. Masud Karim, M. S. Rahman and M. I. Hossain, "A new approach for LSB based image steganography using secret key," 14th International Conference on Computer and Information Technology (ICCIT 2011), Dhaka, 2011, pp. 286–291.
DOI: 10.1109/ICCITechn.2011.6164800 (https://doi.org/10.1109/ICCITechn.2011.6164800)

This paper is cited by the central work (citation number [2]) and is the closest earlier approach: it also uses a secret key to decide how data is placed in the LSBs, instead of plain sequential embedding. The central paper extends that idea with a randomly generated Pixel Locator Sequence (PLS) that is itself encrypted with AES.
```

### Reference in contemporary work
```sh
Saralya Roy and Md. Moinul Islam, "A Hybrid Secured Approach Combining LSB Steganography and AES Using Mosaic Images for Ensuring Data Security," SN Computer Science, vol. 3, art. 153, 2022.
DOI: 10.1007/s42979-022-01046-8 (https://doi.org/10.1007/s42979-022-01046-8)

This paper cites the PLS approach (its reference [40]) as an example of combining random data distribution with AES-encrypted LSB embedding, and proposes a different improvement based on mosaic cover images.
```
