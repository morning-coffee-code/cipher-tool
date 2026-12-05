"""
Custom Cipher (original design)
--------------------------------
"""

import string

ALPHABET = string.ascii_uppercase
alphabet = string.ascii_lowercase


def _numeric_key(key: str):#cipher 1 in [12324]
    key = "".join(ch for ch in key.upper() if ch in ALPHABET)
    if not key:
        raise ValueError ("Key must contain at least one letter (A-Z).")
    return [ALPHABET.index(ch) for ch in key]


def _shift_layer(text: str, shifts, forward: bool = True) -> str:
    result = []
    i = 0
    for char in text:
        if char in ALPHABET:
            shift = shifts[i % len(shifts)]
            if not forward:
                shift = -shift
            new_index = (ALPHABET.index(char) + shift) % 26
            result.append(ALPHABET[new_index])
            i += 1
        else:
            result.append(char)
    return "".join(result)


def _transpose_encrypt(text: str, num_cols: int) -> str:
    rows = [text[i:i + num_cols] for i in range(0, len(text), num_cols)]
    # Pad the last row so every column has something to read.
    if rows and len(rows[-1]) < num_cols:
        rows[-1] = rows[-1] + ("X" * (num_cols - len(rows[-1])))
    columns = ["".join(row[c] for row in rows if c < len(row)) for c in range(num_cols)]
    return "".join(columns)


def _transpose_decrypt(text: str, num_cols: int) -> str:
    num_rows = -(-len(text) // num_cols)  # ceil division
    full_cols = len(text) % num_cols or num_cols
    col_lengths = [num_rows if c < full_cols else num_rows - 1 for c in range(num_cols)]

    columns = []
    pos = 0
    for length in col_lengths:
        columns.append(text[pos:pos + length])
        pos += length

    rows = []
    for r in range(num_rows):
        row = "".join(columns[c][r] for c in range(num_cols) if r < len(columns[c]))
        rows.append(row)
    return "".join(rows)


def encrypt(text: str, key: str) -> str:
    """Encrypt text with the custom shift + transposition cipher."""
    text = text.upper()
    shifts = _numeric_key(key)
    shifted = _shift_layer(text, shifts, forward=True)
    return _transpose_encrypt(shifted, len(shifts))


def decrypt(text: str, key: str) -> str:
   #Decrypt thing that was encrypted with the cipher
    shifts = _numeric_key(key)
    untransposed = _transpose_decrypt(text, len(shifts))
    return _shift_layer(untransposed, shifts, forward=False)
