"""
Vigenere Cipher
---------------

"""

import string

ALPHABET = string.ascii_uppercase


def _clean_key(key: str) -> str:
    key = "".join(ch for ch in key.upper() if ch in ALPHABET)
    if not key:
        raise ValueError("Key must contain at least one letter (A-Z).")
    return key


def encrypt(text: str, key: str) -> str:
    """Encrypt text using a Vigenere cipher with the given keyword."""
    key = _clean_key(key)
    result = []
    key_index = 0
    for char in text.upper():
        if char in ALPHABET:
            shift = ALPHABET.index(key[key_index % len(key)])
            new_index = (ALPHABET.index(char) + shift) % 26
            result.append(ALPHABET[new_index])
            key_index += 1
        else:
            result.append(char)
    return "".join(result)


def decrypt(text: str, key: str) -> str:
    """Decrypt text that was encrypted with the given Vigenere keyword."""
    key = _clean_key(key)
    result = []
    key_index = 0
    for char in text.upper():
        if char in ALPHABET:
            shift = ALPHABET.index(key[key_index % len(key)])
            new_index = (ALPHABET.index(char) - shift) % 26
            result.append(ALPHABET[new_index])
            key_index += 1
        else:
            result.append(char)
    return "".join(result)
