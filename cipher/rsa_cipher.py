import math
import secrets
from typing import NamedTuple
MAX_UNICODE = 0x10FFFF  
class Key(NamedTuple):
    exponent: int
    modulus: int

def is_prime(n: int) -> bool:
    """Trial-division primality test."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % i for i in range(3, math.isqrt(n) + 1, 2))

def random_prime(low: int = 2000, high: int = 5000) -> int:
    """Return a random prime in [low, high]."""
    while True:
        candidate = low + secrets.randbelow(high - low + 1)
        if is_prime(candidate):
            return candidate



def generate_keypair() -> tuple[Key, Key]:
    """Return(public_key, private_key)."""
    p = random_prime()
    q = random_prime()
    while q == p:
        q = random_prime()
    n = p * q
    phi = (p - 1) * (q - 1)

    e = 65537
    while e >= phi or math.gcd(e, phi) != 1:
        e += 2

    d = pow(e, -1, phi)  
    return Key(e, n), Key(d, n)


def encrypt(message: str, public_key: Key) -> list[int]:
    """Encrypt each character"""
    e, n = public_key
    if any(ord(ch) >= n for ch in message):
        raise ValueError("Modulus too small for this text - regenerate keys.")
    return [pow(ord(ch), e, n) for ch in message]


def decrypt(blocks: list[int], private_key: Key) -> str:
    """Decryp blocks back into text."""
    d, n = private_key
    return "".join(chr(pow(block, d, n)) for block in blocks)


if __name__ == "__main__":
    public, private = generate_keypair()
    text = "Hello, RSA!"

    cipher = encrypt(text, public)
    plain = decrypt(cipher, private)
    print("Public key :", public)
    print("Private key:", private)
    print("Cipher     :", cipher)
    print("Decrypted  :", plain)
    assert plain == text
