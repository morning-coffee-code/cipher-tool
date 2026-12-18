"""
Frequency Analysis
-------------------
English text has a well-known letter-frequency fingerprint (E and T
are common, Q and Z are rare). This module scores how "English-like"
a piece of text is, which the brute-force cracker uses to pick the
correct decryption out of many candidates - without ever being told
the key.
"""

import string

# Standard English letter frequencies (percentages), most common first.
ENGLISH_FREQ = {
    'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97, 'N': 6.75,
    'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25, 'L': 4.03, 'C': 2.78,
    'U': 2.76, 'M': 2.41, 'W': 2.36, 'F': 2.23, 'G': 2.02, 'Y': 1.97,
    'P': 1.93, 'B': 1.49, 'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15,
    'Q': 0.10, 'Z': 0.07,
}

# A short common-word list used to give an extra confidence boost -
# real cracked English text will contain several of these.
COMMON_WORDS = {
    "THE", "AND", "YOU", "THAT", "WAS", "FOR", "ARE", "WITH", "HIS",
    "THEY", "THIS", "HAVE", "FROM", "HAD", "WORD", "WHAT", "WERE",
    "WHEN", "YOUR", "CAN", "SAID", "THERE", "EACH", "WHICH", "SHE",
    "DO", "HOW", "THEIR", "IF", "WILL", "UP", "OTHER", "ABOUT", "OUT",
    "MANY", "THEN", "THEM", "THESE", "SO", "SOME", "HER", "WOULD",
    "MAKE", "LIKE", "HIM", "INTO", "TIME", "HAS", "LOOK", "TWO",
    "MORE", "GO", "SEE", "NO", "WAY", "COULD", "MY", "THAN", "FIRST",
    "BEEN", "CALL", "WHO", "OIL", "NOW", "FIND", "LONG", "DOWN",
    "DAY", "DID", "GET", "COME", "MADE", "MAY", "PART", "IS", "IT",
    "IN", "OF", "TO", "AT", "ON", "BE", "WE", "AS", "AN", "OR",
    "SECRET", "MEET", "HELLO", "WORLD",
}


def chi_squared_score(text: str) -> float:
    """
    Compare the letter distribution of `text` to standard English.
    LOWER scores mean the text is a closer match to real English
    (a perfect match would score close to 0).
    """
    text = "".join(ch for ch in text.upper() if ch in string.ascii_uppercase)
    if not text:
        return float("inf")

    length = len(text)
    chi_squared = 0.0
    for letter, expected_pct in ENGLISH_FREQ.items():
        observed = text.count(letter)
        expected = expected_pct / 100 * length
        if expected > 0:
            chi_squared += ((observed - expected) ** 2) / expected
    return chi_squared


def english_word_score(text: str) -> int:
    """Count how many recognizable common English words appear in the text."""
    words = "".join(ch if ch in string.ascii_uppercase else " " for ch in text.upper()).split()
    return sum(1 for word in words if word in COMMON_WORDS)


def readability_score(text: str) -> float:
    """
    Combined score used to rank decryption candidates.
    HIGHER = more likely to be correct, readable English.
    Turns the chi-squared "distance" into a score that rewards word matches.
    """
    chi = chi_squared_score(text)
    word_matches = english_word_score(text)
    # Invert chi-squared (smaller distance = higher score) and add a big
    # bonus per recognizable word, since that is the strongest signal.
    return (1000 / (chi + 1)) + (word_matches * 15)
