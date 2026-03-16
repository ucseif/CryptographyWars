import string
from typing import Optional

ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"

def build_matrix(key: str) -> list[list[str]]:
    key = key.upper().replace("J", "I")
    seen: list[str] = []
    for c in key:
        if c.isalpha() and c not in seen:
            seen.append(c)
    for c in ALPHABET:
        if c not in seen:
            seen.append(c)
    matrix: list[list[str]] = []
    for i in range(5):
        row: list[str] = []
        for j in range(5):
            row.append(seen[i * 5 + j])
        matrix.append(row)
    return matrix


def find_pos(matrix: list[list[str]], ch: str) -> tuple[int, int]:
    ch = ch.replace("J", "I")
    for r, row in enumerate(matrix):
        for c, char in enumerate(row):
            if char == ch:
                return r, c
    raise ValueError(f"Character {ch} not found in matrix")


def decrypt_pair(m: list[list[str]], a: str, b: str) -> str:
    r1, c1 = find_pos(m, a)
    r2, c2 = find_pos(m, b)
    if r1 == r2:
        return m[r1][(c1 - 1) % 5] + m[r2][(c2 - 1) % 5]
    elif c1 == c2:
        return m[(r1 - 1) % 5][c1] + m[(r2 - 1) % 5][c2]
    else:
        return m[r1][c2] + m[r2][c1]


def remove_padding(plaintext: str) -> str:
    result: list[str] = list(plaintext)

    if result and result[-1] == 'Z':
        result.pop()


    if result and result[-1] == 'X':
        result.pop()

    cleaned: list[str] = []
    i = 0
    while i < len(result):
        if (result[i] == 'X'
                and i > 0
                and i < len(result) - 1
                and result[i - 1] == result[i + 1]):
            i += 1
        else:
            cleaned.append(result[i])
            i += 1

    return ''.join(cleaned)


def decrypt_playfair(cipher: str, key: str) -> str:
    cipher = cipher.upper().replace(" ", "")

    if len(cipher) % 2 != 0:
        raise ValueError("Cipher length must be even")

    matrix = build_matrix(key)

    pt = ""
    for i in range(0, len(cipher), 2):
        pt += decrypt_pair(matrix, cipher[i], cipher[i + 1])

    pt = remove_padding(pt)
    return pt


# ===== MAIN =====
key = input("Enter key: ")
cipher = input("Enter cipher: ")

plaintext = decrypt_playfair(cipher, key)
print("\nDecrypted text:", plaintext)