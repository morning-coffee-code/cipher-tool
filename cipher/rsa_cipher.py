"""
RSA Cipher (built from scratch)
--------------------------------

"""

import random
import math


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % i == 0:
            return False
    return True


def generate_prime(min_val: int = 100, max_val: int = 300) -> int:
    while True:
        candidate = random.randint(min_val, max_val)
        if is_prime(candidate):
            return candidate


def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def mod_inverse(e: int, phi: int) -> int:
    """Extended Euclidean algorithm to find the modular inverse of e mod phi."""
    old_r, r = e, phi
    old_s, s = 1, 0
    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
    return old_s % phi


def generate_keypair():
    """Generate a fresh (public_key, private_key) pair. Each key is (exponent, n)."""
    p = generate_prime()
    q = generate_prime()
    while p == q:
        q = generate_prime()

    n = p * q
    phi = (p - 1) * (q - 1)

    e = 65537 if 65537 < phi and gcd(65537, phi) == 1 else 3
    while gcd(e, phi) != 1:
        e += 2

    d = mod_inverse(e, phi)

    return (e, n), (d, n), (p, q)


def encrypt(message: str, public_key):
    """Encrypt text by encoding each character as its own block."""
    e, n = public_key
    if ord(max(message, default="\x00")) >= n:
        raise ValueError("Key too small for this text - regenerate keys.")
    return [pow(ord(char), e, n) for char in message]


def decrypt(cipher_blocks, private_key) -> str:
    """Decrypt a list of integer blocks back into the original text."""
    d, n = private_key
    return "".join(chr(pow(block, d, n)) for block in cipher_blocks)
