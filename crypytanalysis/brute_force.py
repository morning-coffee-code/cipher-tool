"""
Brute-Force Cryptanalysis
--------------------------
Tries every possible key for a cipher and uses frequency_analysis to
automatically pick out the most "English-like" result - cracking the
message WITHOUT ever being told the key.
"""

import string
from ciphers import caesar, vigenere
from cryptanalysis.frequency_analysis import readability_score

ALPHABET = string.ascii_uppercase


def crack_caesar(ciphertext: str):
    """
    Try all 26 possible shifts. Returns a list of
    (shift, decrypted_text, score) sorted best-first, plus the best guess.
    """
    attempts = []
    for shift in range(26):
        decrypted = caesar.decrypt(ciphertext, shift)
        score = readability_score(decrypted)
        attempts.append((shift, decrypted, score))

    attempts.sort(key=lambda item: item[2], reverse=True)
    best = attempts[0]
    return attempts, best


def _index_of_coincidence(text: str) -> float:
    """Measures how 'clumped' letter frequencies are - helps estimate key length."""
    text = "".join(ch for ch in text.upper() if ch in ALPHABET)
    n = len(text)
    if n < 2:
        return 0.0
    freqs = {letter: text.count(letter) for letter in set(text)}
    numerator = sum(f * (f - 1) for f in freqs.values())
    return numerator / (n * (n - 1))


def guess_vigenere_key_length(ciphertext: str, max_len: int = 6):
    """
    Estimate the Vigenere key length by testing which length produces
    the highest average index of coincidence across its columns
    (a real key length gives clumpier, more English-like columns).
    """
    letters_only = "".join(ch for ch in ciphertext.upper() if ch in ALPHABET)
    best_len, best_ioc = 1, 0.0

    for key_len in range(1, max_len + 1):
        columns = ["".join(letters_only[i::key_len]) for i in range(key_len)]
        avg_ioc = sum(_index_of_coincidence(col) for col in columns) / key_len
        if avg_ioc > best_ioc:
            best_ioc, best_len = avg_ioc, key_len

    return best_len


def crack_vigenere(ciphertext: str, max_key_len: int = 6):
    """
    Estimates the key length, then cracks each column independently
    as its own Caesar cipher using frequency analysis. Returns the
    recovered key and decrypted text.
    """
    key_len = guess_vigenere_key_length(ciphertext, max_key_len)
    letters_only = "".join(ch for ch in ciphertext.upper() if ch in ALPHABET)

    recovered_key = ""
    for i in range(key_len):
        column = letters_only[i::key_len]
        # Which Caesar shift makes this column look most like English?
        _, best = crack_caesar(column)
        shift = best[0]
        recovered_key += ALPHABET[shift]

    decrypted = vigenere.decrypt(ciphertext, recovered_key)
    return recovered_key, decrypted, key_len
