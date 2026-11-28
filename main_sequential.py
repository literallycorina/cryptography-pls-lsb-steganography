"""AES + sequential LSB (no PLS). Same prompts as main.py minus the PLS password.

This is the baseline we compare the paper's PLS method against: the AES-encrypted
message is written into the pixels in order (pixel 0, 1, 2, ...) instead of at
random positions, so no pls.txt.enc file is needed to decode it.

Reads images/in<N>.png and writes images/seq_out<N>.png, so the authors'
out*.png files are never touched.

Usage:
    python3 main_sequential.py   # E -> image number -> message -> password
    python3 main_sequential.py   # D -> same image number -> password
"""
import os

import AES as Cipher          # AES-256 encrypt/decrypt of the message (hex string in/out)
import SequentialLSB as seq   # sequential LSB embedding/extraction


def ask_image():
    """Ask for an image number and return (cover path, stego path) for it."""
    n = input("Image number (1-5) :").strip()
    return f"images/in{n}.png", f"images/seq_out{n}.png"


def main():
    """Run one encode (E) or decode (D) based on the user's choice."""
    select = input("Enter E for Encoding D for Decoding :").strip().upper()

    # ---- Encoding: encrypt the message with AES, then hide it in the image ----
    if select == 'E':
        cover, stego = ask_image()
        if not os.path.exists(cover):
            print("Image is not Present")
            return
        secretMessage = input("Enter the secret message :")
        passwordText = input("Password :")

        # Encrypt first, so even someone who reads the LSBs only sees ciphertext (hex)
        encodedMessage = Cipher.encrypt(secretMessage, passwordText)
        print(encodedMessage)

        # Write the ciphertext into the pixels in order; fails if the image is too small
        try:
            seq.encode(cover, stego, encodedMessage)
        except ValueError as e:
            print("Encoding failed:", e)
            return
        print("Stego image saved to", stego)

    # ---- Decoding: read the hidden ciphertext back out, then decrypt it ----
    elif select == 'D':
        _, stego = ask_image()  # only the stego image is needed to decode
        if not os.path.exists(stego):
            print("Stego image is not present:", stego)
            return
        try:
            # Read pixels in order until the stop bit marks the end of the message
            decodedText = seq.decode(stego)

            # AES output is stored as hex; anything else means no message was hidden here
            if (not decodedText or len(decodedText) % 2 != 0
                    or any(c not in "0123456789abcdef" for c in decodedText)):
                raise ValueError("No hidden message found in this image.")
            print(decodedText)

            # A wrong password raises ValueError in AES.decrypt instead of crashing
            password = input("Enter the password :")
            finalMessage = Cipher.decrypt(decodedText, password)
        except ValueError as e:
            print("Decoding failed:", e)
            return
        print("Final message :", finalMessage)

    else:
        print("Please enter E or D.")


if __name__ == "__main__":
    main()
