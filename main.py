import LSB as lsb
import AES as Cipher
import os


def main():
    select = input("Enter E for Encoding D for Decoding :").strip().upper()
    if select == 'E':
        if os.path.exists("out.txt"):
            os.remove("out.txt")
        if os.path.exists("pls.txt.enc"):
            os.remove("pls.txt.enc")
        if os.path.exists("pls.txt"):
            os.remove("pls.txt")
        if os.path.exists(lsb.STEGO_IMAGE):
            os.remove(lsb.STEGO_IMAGE)

        if os.path.exists(lsb.COVER_IMAGE):
            secretMessage = input("Enter the secret message :")
            passwordText = input("Password :")
            encodedMessage = Cipher.encrypt(secretMessage, passwordText)
            print(encodedMessage)
            try:
                lsb.LsbEncoding(encodedMessage)
            except ValueError as e:
                print("Encoding failed:", e)
            finally:
                # never leave the plaintext PLS on disk
                if os.path.exists("pls.txt"):
                    os.remove("pls.txt")
        else:
            print("Image is not Present")

    elif select == 'D':
        if not os.path.exists("pls.txt.enc"):
            print("PLS file is not present !")
            return
        try:
            decodedText = lsb.LsbDecoding()
            print(decodedText)
            password = input("Enter the password :")
            finalMessage = Cipher.decrypt(decodedText, password)
        except ValueError as e:
            print("Decoding failed:", e)
            print("pls.txt.enc was kept, so you can try again.")
            return
        print("Final message :", finalMessage)
        # The PLS is single-use: delete it only after a successful decode.
        os.remove("pls.txt.enc")

    else:
        print("Please enter E or D.")


if __name__ == "__main__":
    main()
