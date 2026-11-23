# AI_AUDIT — Team AI Verification Log

**CS 4379H Cryptography, Fall 2026**

**Team name / number:** 10

**Paper:** LSB Steganography Using Pixel Locator Sequence with AES

**AI assistant(s) used (name and version):** Claude (Opus 5.5)

---

## How to use this log

AI use in this project is required, not banned. Every AI output your team relies on (a claim you repeat, a citation you include, code you commit, an idea you adopt) must appear here as one row, whether or not it turned out to be correct. You do not need to log throwaway drafts or outputs you discarded without using.

One log per team, kept in the root of your GitHub repository and updated as you work, not reconstructed at the end. Commit history should show it growing over the semester. The completeness and honesty of this log is graded under Project Code; catching an AI error earns credit, hiding one costs it.

## Categories

| Code | Category |
|------|----------|
| FC | Fabricated citation (paper, author, or venue that does not exist or does not say what was claimed) |
| NA | Nonexistent API or function (library, method, flag, or parameter that does not exist) |
| MR | Misstated result (real source, but the number, finding, or claim is wrong) |
| CW | Code runs but is wrong (executes without error, output is incorrect) |
| OC | Overclaim (true in a narrow case, stated as general) |
| OK | Verified correct (the output survived verification) |

## Log

_Role is one of: Reviewer, Archaeologist, Student Researcher, Reproducibility Checker, Quanta Correspondent. Add rows as needed._

| # | Date | Role | What the AI claimed or produced | Category | Verified? (yes / no / partially) | How you checked it | Team member |
|---|------|------|---------------------------------|----------|----------------------------------|--------------------|-------------|
| 1 | 10/1/26 | Reproducibility Checker | Gave a few proposals ranging in difficulty level and bug fixes in authors' repo | OK | Yes | Repo has correct code for PLS & sequential LSB (will use AES for both) | Corina |
| 2 | 10/7/26 | Student Researcher | Created the proposal presentation slides and the cat meme image ("just a cat pic, officer") | OK | Partially | Team reviewed the slides and meme by eye; no line-by-line check against the paper | Corina |
| 3 | 11/22/26 | Reproducibility Checker | Fixed bugs in `LSB.py`: (a) shuffle used `randint(0, i+1)`, an off-by-one that could crash with IndexError and was not a uniform shuffle, replaced with a partial Fisher-Yates matching Algorithm 1 of the paper, using the OS's cryptographic RNG; (b) cover image was opened at import time, so a missing image crashed before main.py could print "Image is not Present", now opened only when needed; (c) added a capacity check (message too long gave IndexError); (d) covers converted to RGB so RGBA/palette images don't corrupt the message; (e) decrypted PLS is converted to ints, checked, and its temp file always deleted; wrong PLS password now raises a clear error. Bit-embedding logic left unchanged so results stay comparable to the paper | OK | Yes | Claude ran encode/decode round trips on a scratch copy: square and non-square images, RGBA cover, too-long message, missing image, 20,000 shuffles on a 6-pixel image (0 failures; old code failed ~20% on 4 pixels). Re-run in the repo on 11/23/26 before pushing: encode/decode round trip with the paper's test message succeeded, and PSNR.py ran on all images except Image2 (out2.png missing). | Corina |
| 4 | 11/22/26 | Reproducibility Checker | Fixed bugs in `AES.py`: (a) non-ASCII messages (e.g. `café ✓`) crashed with `ValueError: bytes must be in range(0, 256)`, now encoded as UTF-8 before encryption; (b) wrong message password crashed with UnicodeDecodeError, now raises a clear "Wrong message password" error. Fixed IV/salt left as-is for now (changes payload size, deferred) | OK | Yes | Claude tested `café ✓` round trip and wrong-password then retry on a scratch copy. Re-run in the repo on 11/23/26 before pushing: encode/decode round trip with the paper's test message succeeded, and PSNR.py ran on all images except Image2 (out2.png missing). | Corina |
| 5 | 11/22/26 | Reproducibility Checker | Fixed bugs in `main.py`: (a) `pls.txt.enc` was deleted before decoding finished, so one wrong password destroyed the only key file; now deleted only after a successful decode; (b) decoding errors are caught and print a message instead of a traceback; (c) plaintext `pls.txt` always removed after encoding, even on error; (d) accepts lowercase e/d; (e) `main()` wrapped in `if __name__ == "__main__"` | OK | Yes | Claude tested wrong PLS password and wrong message password followed by a successful retry with the same `pls.txt.enc`. Re-run in the repo on 11/23/26 before pushing: encode/decode round trip with the paper's test message succeeded, and PSNR.py ran on all images except Image2 (out2.png missing). | Corina |
| 6 | 11/22/26 | Reproducibility Checker | Fixed bug in `PSNR.py`: MSE subtracted the images as uint8, so negative differences wrapped around (e.g. 3 - 5 = 254) and MSE/PSNR were wrong; now computed in float. Removed unused `err` variable | OK | Yes | Claude recomputed MSE/PSNR independently in float with NumPy and compared. Re-run in the repo on 11/23/26 before pushing: encode/decode round trip with the paper's test message succeeded, and PSNR.py ran on all images except Image2 (out2.png missing). Corrected values: in1 45.77 dB (was 45.87), in3 48.34 (48.34), in4 47.07 (47.34), in5 44.36 (44.62) | Corina |
| 7 | | | | | | | |
| 8 | | | | | | | |
| 9 | | | | | | | |
| 10 | | | | | | | |

## End-of-semester summary (fill in before the final demo)

- **Total AI outputs logged:** ______
- **Verified correct:** ______
- **Failed verification:** ______

**The two most consequential AI failures** (present these in Task 6, lessons learned):

- **Failure 1:**
- **Failure 2:**

**Which verification habit saved your team the most time?**

