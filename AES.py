import binascii
import pbkdf2
import pyaes

passwordSalt = b'\\`\xd6\xdaB\x03\xdd\xd4z\xb6p\xe8O\xf0\xa8\xc0'
iv = 113573230825063269301116483319046608643543151989648198772824118452040014644050


def encrypt(raw, password):
    key = pbkdf2.PBKDF2(password, passwordSalt).read(32)
    aes = pyaes.AESModeOfOperationCTR(key, pyaes.Counter(iv))
    # Encode to UTF-8 bytes first: pyaes can't handle characters above 255.
    cipherByte = aes.encrypt(raw.encode('utf-8'))
    return binascii.hexlify(cipherByte).decode('utf-8')


def decrypt(cipherText, password):
    try:
        cipherByte = binascii.unhexlify(cipherText.encode('latin-1'))
    except (binascii.Error, UnicodeEncodeError):
        raise ValueError("Hidden data is not valid ciphertext (wrong PLS?).")
    key = pbkdf2.PBKDF2(password, passwordSalt).read(32)
    aes = pyaes.AESModeOfOperationCTR(key, pyaes.Counter(iv))
    originalByte = aes.decrypt(cipherByte)
    try:
        return originalByte.decode('utf-8')
    except UnicodeDecodeError:
        raise ValueError("Wrong message password.")
