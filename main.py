"""
Cipher Tool - Encrypt, Decrypt, and Crack Ciphers
---------------------------------------------------
A pure-Python, console-based application. No tkinter, no files, no
database of any kind. Every key, message, and history entry lives in
plain Python variables for the duration of the program only - this
is VOLATILE memory, meaning everything is lost the moment the
program exits (there is nothing written to disk).

Run with:
    python main.py
"""

from ciphers import caesar, vigenere, custom_cipher, rsa_cipher
from cryptanalysis.brute_force import crack_caesar, crack_vigenere

# ---------------------------------------------------------------------------
# VOLATILE (in-memory only) session storage
# ---------------------------------------------------------------------------
# Nothing here ever touches a file or a database - it exists only in RAM
# while the program is running, and disappears the instant it closes.
session_history = []      # list of dicts describing every operation performed
rsa_keys = None            # holds (public_key, private_key) once generated, in memory only


def remember(entry: dict):
    """Add an operation to the in-memory session history."""
    session_history.append(entry)


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def print_header():
    print("=" * 50)
    print("=== CIPHER TOOL ===")
    print("=" * 50)


def choose_cipher():
    print("\nChoose cipher: [1] Caesar  [2] Vigenere  [3] Custom  [4] RSA")
    return input("> ").strip()


def pause():
    input("\nPress Enter to continue...")


# ---------------------------------------------------------------------------
# Encrypt / Decrypt modes
# ---------------------------------------------------------------------------

def handle_encrypt():
    cipher_choice = choose_cipher()
    message = input("\nEnter message: ").strip()

    if cipher_choice == "1":
        shift = int(input("Enter shift value (0-25): ").strip())
        result = caesar.encrypt(message, shift)
        print(f"\nEncrypted message: {result}")
        print(f"Key used: shift={shift}")
        remember({"type": "Caesar", "action": "encrypt", "key": shift,
                  "input": message, "output": result})

    elif cipher_choice == "2":
        key = input("Enter keyword: ").strip()
        result = vigenere.encrypt(message, key)
        print(f"\nEncrypted message: {result}")
        print(f"Key used: {key.upper()}")
        remember({"type": "Vigenere", "action": "encrypt", "key": key.upper(),
                  "input": message, "output": result})

    elif cipher_choice == "3":
        key = input("Enter keyword (letters only): ").strip()
        result = custom_cipher.encrypt(message, key)
        print(f"\nEncrypted message: {result}")
        print(f"Key used: {key.upper()}")
        remember({"type": "Custom", "action": "encrypt", "key": key.upper(),
                  "input": message, "output": result})

    elif cipher_choice == "4":
        handle_rsa_encrypt(message)

    else:
        print("Invalid cipher choice.")


def handle_decrypt():
    cipher_choice = choose_cipher()
    message = input("\nEnter encrypted message: ").strip()

    if cipher_choice == "1":
        shift = int(input("Enter shift value used to encrypt (0-25): ").strip())
        result = caesar.decrypt(message, shift)
        print(f"\nDecrypted message: {result}")
        remember({"type": "Caesar", "action": "decrypt", "key": shift,
                  "input": message, "output": result})

    elif cipher_choice == "2":
        key = input("Enter keyword: ").strip()
        result = vigenere.decrypt(message, key)
        print(f"\nDecrypted message: {result}")
        remember({"type": "Vigenere", "action": "decrypt", "key": key.upper(),
                  "input": message, "output": result})

    elif cipher_choice == "3":
        key = input("Enter keyword (letters only): ").strip()
        result = custom_cipher.decrypt(message, key)
        print(f"\nDecrypted message: {result}")
        remember({"type": "Custom", "action": "decrypt", "key": key.upper(),
                  "input": message, "output": result})

    elif cipher_choice == "4":
        handle_rsa_decrypt()

    else:
        print("Invalid cipher choice.")


def handle_rsa_encrypt(message):
    global rsa_keys
    print("\nGenerating fresh RSA key pair (kept in memory only)...")
    public_key, private_key, primes = rsa_cipher.generate_keypair()
    rsa_keys = (public_key, private_key)

    print(f"Primes used (p, q): {primes}")
    print(f"Public Key  (e, n): {public_key}")
    print(f"Private Key (d, n): {private_key}")

    try:
        cipher_blocks = rsa_cipher.encrypt(message, public_key)
    except ValueError as e:
        print(f"\nError: {e}")
        return

    print(f"\nEncrypted (ciphertext blocks): {cipher_blocks}")
    remember({"type": "RSA", "action": "encrypt", "key": public_key,
              "input": message, "output": cipher_blocks})


def handle_rsa_decrypt():
    global rsa_keys
    if rsa_keys is None:
        print("\nNo RSA key pair in memory yet. Encrypt something with RSA first.")
        return

    public_key, private_key = rsa_keys
    print (f"Using in-memory Private Key (d, n): {private_key}")
    raw = input("Enter ciphertext blocks, comma-separated (e.g. 2790,101,55): ").strip()

    try:
        blocks = [int(x.strip()) for x in raw.split(",") if x.strip()]
        result = rsa_cipher.decrypt(blocks, private_key)
    except ValueError:
        print("Invalid ciphertext format.")
        return

    print(f"\nDecrypted message: {result}")
    remember({"type": "RSA", "action": "decrypt", "key": private_key,
              "input": blocks, "output": result})


# ---------------------------------------------------------------------------
# Cryptanalysis / crack mode
# ---------------------------------------------------------------------------

def handle_crack():
    print("\nCrack: [1] Caesar (unknown shift)  [2] Vigenere (unknown keyword)")
    choice = input("> ").strip()
    ciphertext = input("\nEnter encrypted message: ").strip()

    if choice == "1":
        print("\nRunning brute-force + frequency analysis...\n")
        attempts, best = crack_caesar(ciphertext)

        for shift, decrypted, score in sorted(attempts, key=lambda a: a[0]):
            marker = "  <-- Best match!" if shift == best[0] else ""
            print(f"Shift {shift:>2}: {decrypted:<45} (score: {score:6.1f}){marker}")

        print(f"\nCipher cracked! Detected shift: {best[0]}")
        print(f"Decrypted message: {best[1]}")
        remember({"type": "Caesar", "action": "crack", "key": best[0],
                  "input": ciphertext, "output": best[1]})

    elif choice == "2":
        print("\nEstimating key length and cracking column by column...\n")
        key, decrypted, key_len = crack_vigenere(ciphertext)

        print(f"Estimated key length: {key_len}")
        print(f"Recovered key: {key}")
        print(f"\nDecrypted message: {decrypted}")
        remember({"type": "Vigenere", "action": "crack", "key": key,
                  "input": ciphertext, "output": decrypted})

    else:
        print("Invalid choice.")


# ---------------------------------------------------------------------------
# Session history (volatile - lost when the program quits)
# ---------------------------------------------------------------------------

def show_history():
    print("\n--- Session History (in-memory only, not saved to disk) ---")
    if not session_history:
        print("No operations performed yet this session.")
        return

    for i, entry in enumerate(session_history, start=1):
        print(f"\n[{i}] {entry['type']} - {entry['action'].upper()}")
        print(f"    Key/shift : {entry['key']}")
        print(f"    Input     : {entry['input']}")
        print(f"    Output    : {entry['output']}")


# ---------------------------------------------------------------------------
# Main program loop
# ---------------------------------------------------------------------------

def main():
    while True:
        print_header()
        print("\nChoose mode:")
        print("[1] Encrypt")
        print("[2] Decrypt")
        print("[3] Crack Unknown Cipher")
        print("[4] View Session History")
        print("[5] Quit")
        choice = input("> ").strip()

        if choice == "1":
            handle_encrypt()
        elif choice == "2":
            handle_decrypt()
        elif choice == "3":
            handle_crack()
        elif choice == "4":
            show_history()
        elif choice == "5":
            print("\nExiting. All session data (kept only in memory) is now discarded.")
            break
        else:
            print("\nInvalid choice. Please select a number between 1 and 5.")

        pause()
        print("\n" * 2)


if __name__ == "__main__":
    main()
