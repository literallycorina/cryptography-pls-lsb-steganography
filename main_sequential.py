"""AES + sequential LSB (no PLS). Same prompts as main.py minus the PLS password.

Reads images/in<N>.png and writes images/seq_out<N>.png, so the authors'
out*.png files are never touched.
"""
import os

import AES as Cipher
import SequentialLSB as seq


def ask_image():
    n = input("Image number (1-5) :").strip()
    return f"images/in{n}.png", f"images/seq_out{n}.png"


def main():
    select = input("Enter E for Encoding D for Decoding :").strip().upper()
    if select == 'E':
        cover, stego = ask_image()
        if not os.path.exists(cover):
            print("Image is not Present")
            return
        secretMessage = input("Enter the secret message :")
        passwordText = input("Password :")
        encodedMessage = Cipher.encrypt(secretMessage, passwordText)
        print(encodedMessage)
        try:
            seq.encode(cover, stego, encodedMessage)
        except ValueError as e:
            print("Encoding failed:", e)
            return
        print("Stego image saved to", stego)

    elif select == 'D':
        _, stego = ask_image()
        if not os.path.exists(stego):
            print("Stego image is not present:", stego)
            return
        try:
            decodedText = seq.decode(stego)
            # AES output is stored as hex; anything else means no message was hidden here
            if (not decodedText or len(decodedText) % 2 != 0
                    or any(c not in "0123456789abcdef" for c in decodedText)):
                raise ValueError("No hidden message found in this image.")
            print(decodedText)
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
