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
| 1 | 9/27/26 | Reviewer | It did a review on the original paper | OK | yes | I had read the paper so I made sure nothing was made up | Alejandra |
| 2 | 10/1/26 | Reproducibility Checker | Gave a few proposals ranging in difficulty level and bug fixes in authors' repo | OK | Yes | Repo has correct code for PLS & sequential LSB (will use AES for both) | Corina |
| 3 | 10/7/26 | Student Researcher | Created the proposal presentation slides and the cat meme image ("just a cat pic, officer") | OK | Partially | Team reviewed the slides and meme by eye; no line-by-line check against the paper | Corina |
| 4 | 11/22/26 | Reproducibility Checker | Fixed `LSB.py`: off-by-one in the PLS shuffle (could crash), image loaded at import, no capacity check, RGBA images, wrong PLS password crash | OK | Yes | Ran encode/decode tests (incl. edge cases) and a full run before pushing | Corina |
| 5 | 11/22/26 | Reproducibility Checker | Fixed `AES.py`: non-ASCII messages crashed; wrong password now gives a clear error | OK | Yes | Tested `café ✓` and wrong-password retry | Corina |
| 6 | 11/22/26 | Reproducibility Checker | Fixed `main.py`: `pls.txt.enc` was deleted even when decoding failed; errors now handled | OK | Yes | Tested wrong passwords, then retry succeeded | Corina |
| 7 | 11/22/26 | Reproducibility Checker | Fixed `PSNR.py`: uint8 overflow gave wrong MSE/PSNR | OK | Yes | Recomputed MSE/PSNR in float and compared | Corina |
| 8 | 11/23/26 | Reproducibility Checker | Wrote `SequentialLSB.py` and `main_sequential.py`: AES + sequential LSB (no PLS), stop bit marks end of message | OK | Yes | Encode/decode worked on images 1-5, plus non-ASCII, too-long and non-stego image tests | Corina |
| 9 | 11/23/26 | Reproducibility Checker | Wrote `experiments.py`: PLS vs sequential (MSE/PSNR, pls.txt.enc overhead, change maps) | OK | Yes | Script checks every round trip decodes; PLS results match manual `main.py` runs (~73-81 dB) | Corina |
| 10 | 11/22/26 | Reproducibility Checker | Said Table I couldn't be reproduced and gave embedding commands instead of the right one (`python3 PSNR.py` on the authors' `out*.png`) | OC | No | Found the right command from an image in the repo; PSNR.py then matched Table I within 0.3 dB | Corina |
| 11 | 11/22/26 | Reproducibility Checker | Explained why PLS on the images gives ~70-80 dB: only ~318 pixels change, each value by at most 1 (MSE ~0.003) | OK | Partially | Own runs gave 73-81 dB and the math checks out; why the authors' `out*.png` differ so much can't be confirmed without the authors | Corina |
| 12 | 11/23/26 | Reproducibility Checker | Misstated pixel count for the paper's message (168 pixels / 56 bytes; actually 318 pixels / 106 hex chars) | MR | No | Caught when `experiments.py` printed 318 pixels; corrected | Corina |
| 13 | 11/25/26 | Archaeologist | Located a paper cited in the current one and another one citing the current paper | OK | yes | Made sure both papers existed and were referenced on the paper or referenced the paper, respectively | Alejandra |
| 14 | 10/4/26 | Quanta Correspondent | Broad-audience summary of the paper; said the authors interpret the PSNR results as acceptable quality | MR | Partially | Compared with our own overview (proposal, Task 1): summary matched, but the paper never interprets PSNR (logged after the fact) | Alejandra |
| 15 | 9/26/26 | Student Researcher | It gave the AI-suggested ideas for the AI Idea Appendix. | OK | Yes | Looked over the paper and made sure that the ideas were applicable. | Lara |
| 16 | 12/3/26 | Reproducibility Checker | Wrote `prepare_photos.py` and extended `experiments.py` to run 4 of our own photos (images 6-9) | OK | Partially | AI ran `experiments.py` on all 8 images; its built-in check confirmed every message decoded correctly. Team rerun pending | Corina |
| 17 | 12/3/26 | Reproducibility Checker | Wrote the long funny message and the message-length test; on images 1 and 3-9 it reported PSNR falls about 10 dB per 10x more text | OK | Partially | AI ran 3 message lengths on 8 images with both methods; results in `message_length.csv` show the drop. Team rerun pending | Corina |
| 18 | 12/3/26 | Reproducibility Checker | Said PLS scored higher than sequential in every test; that was one run, and it does not always hold | OC | No | A later `experiments.py` run by the AI showed sequential ahead on Image1 with the short message (73.44 vs. 73.36 dB); conclusion corrected to "usually" | Corina |

## End-of-semester summary (fill in before the final demo)

- **Total AI outputs logged:** 18
- **Verified correct:** 14
- **Failed verification:** 4

**The two most consequential AI failures** (present these in Task 6, lessons learned):

- **Failure 1:** The AI said Table I couldn't be reproduced and gave us embedding commands that produced ~74-81 dB instead of the paper's 44-48 dB. The right step was simply running `python3 PSNR.py` on the authors' own output images files, which we found from an image in the repo.
- **Failure 2:** The AI said the paper's message needed 168 pixels / 56 bytes, when it actually takes 318 pixels (106 hex characters after AES encryption). We caught it only because `experiments.py` printed the real pixel count; if we had trusted the AI's number, our capacity and overhead comparison between PLS and sequential LSB would have been wrong.

**Which verification habit saved your team the most time?**

Having a full understanding of the original repo from the authors. Because of that, we could compare the AI's results against a known reference before trusting them: the paper's Table I values and the authors' own image files.
