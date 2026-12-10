
import string
from ciphers import caesar, vigenere
from cryptanalysis.frequency_analysis import readability_score
ALPHABET = string.ascii_uppercase

def crack_caesar(ciphertext: str):  
    attempts = []
    for shift in range(26):
        decrypted = caesar.decrypt(ciphertext, shift)
        score = readability_score(decrypted)
        attempts.append((shift, decrypted, score))

    attempts.sort(key=lambda item: item[2], reverse=True)
    best = attempts[0]
    return attempts, best

def _index_of_coincidence(text: str) -> float:
    text = "".join(ch for ch in text.upper() if ch in ALPHABET)
    n = len(text)
    if n < 2:
        return 0.0
    freqs = {letter: text.count(letter) for letter in set(text)}
    numerator = sum(f * (f - 1) for f in freqs.values())
    return numerator / (n * (n - 1))


def guess_vigenere_key_length(ciphertext: str, max_len: int = 6):
   
    letters_only = "".join(ch for ch in ciphertext.upper() if ch in ALPHABET)
    best_len, best_ioc = 1, 0.0

    for key_len in range(1, max_len + 1):
        columns = ["".join(letters_only[i::key_len]) for i in range(key_len)]
        avg_ioc = sum(_index_of_coincidence(col) for col in columns) / key_len
        if avg_ioc > best_ioc:
            best_ioc, best_len = avg_ioc, key_len

    return best_len


def crack_vigenere(ciphertext: str, max_key_len: int = 6):
    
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
