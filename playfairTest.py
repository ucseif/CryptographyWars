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

    # شيل Z من الآخر لو padding
    if result and result[-1] == 'Z':
        result.pop()

    # ===== FIX =====
    # شيل X من الآخر لو padding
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


# ===== TEST CASES =====

def encrypt_playfair(plain: str, key: str) -> str:
    plain = plain.upper().replace("J", "I").replace(" ", "")
    matrix = build_matrix(key)
    pairs: list[tuple[str, str]] = []
    i = 0
    while i < len(plain):
        a = plain[i]
        if i + 1 >= len(plain):
            b = 'Z'; i += 1
        elif plain[i] == plain[i + 1]:
            b = 'X'; i += 1
        else:
            b = plain[i + 1]; i += 2
        pairs.append((a, b))

    def encrypt_pair(m: list[list[str]], a: str, b: str) -> str:
        r1, c1 = find_pos(m, a)
        r2, c2 = find_pos(m, b)
        if r1 == r2:
            return m[r1][(c1 + 1) % 5] + m[r2][(c2 + 1) % 5]
        elif c1 == c2:
            return m[(r1 + 1) % 5][c1] + m[(r2 + 1) % 5][c2]
        else:
            return m[r1][c2] + m[r2][c1]

    return ''.join(encrypt_pair(matrix, a, b) for a, b in pairs)


def run_tests() -> None:
    results: list[str] = []

    def test(name: str, cipher: str, key: str, expected: str) -> None:
        got = decrypt_playfair(cipher, key)
        status = "✅ PASS" if got == expected else f"❌ FAIL → got: {got}"
        results.append(f"{status} | {name}")

    # 1. حالة عادية بدون padding
    test(
        name="Normal — no padding",
        cipher="ZERLKISAKWSEBNXBKIHWKWKBMYLY",
        key="XYLOPHONES",
        expected="VAMPIRESQUENCHTHIRSTQUICKLY"
    )

    # 2. Z padding — عدد حروف فردي
    test(
        name="Z padding — odd length plaintext",
        cipher=encrypt_playfair("SENDTHEMAP", "CRYPTOLOGY"),
        key="CRYPTOLOGY",
        expected="SENDTHEMAP"
    )

    # 3. X في الكلمة الأصلية مش padding
    test(
        name="X padding — double letters inserted (BALLOON)",
        cipher=encrypt_playfair("BALLOON", "STARGAZER"),
        key="STARGAZER",
        expected="BALLOON"
    )

    # 4. الحالتين X + Z مع بعض
    test(
        name="X and Z padding combined (MEETMEATNOON)",
        cipher=encrypt_playfair("MEETMEATNOON", "BLACKWOOD"),
        key="BLACKWOOD",
        expected="MEETMEATNOON"
    )

    # 5. J بيتحول لـ I
    test(
        name="J treated as I",
        cipher=encrypt_playfair("INJECT", "KEYWORD"),
        key="KEYWORD",
        expected="INIECT"
    )

    # 6. حروف صغيرة ومسافات في الـ cipher
    test(
        name="Lowercase and spaces in cipher",
        cipher="zerlkisakwsebnxbkihwkwkbmyly",
        key="xylophones",
        expected="VAMPIRESQUENCHTHIRSTQUICKLY"
    )

    # 7. حرف واحد بس — Z padded
    test(
        name="Single char — Z padded",
        cipher=encrypt_playfair("A", "KEYWORD"),
        key="KEYWORD",
        expected="A"
    )

    # 8. حرفين متشابهين في الآخر + عدد فردي
    test(
        name="Double letters at end + odd length (SUCCESS)",
        cipher=encrypt_playfair("SUCCESS", "MATRIX"),
        key="MATRIX",
        expected="SUCCESS"
    )

    # 9. keyword فيه حروف متكررة
    test(
        name="Keyword with repeated letters (MISSISSIPPI)",
        cipher=encrypt_playfair("HELLOWORLD", "MISSISSIPPI"),
        key="MISSISSIPPI",
        expected="HELLOWORLD"
    )

    # 10. نص كله نفس الحرف
    test(
        name="All same letters (AAAA)",
        cipher=encrypt_playfair("AAAA", "KEYWORD"),
        key="KEYWORD",
        expected="AAAA"
    )

    print("\n===== PLAYFAIR DECRYPT TEST RESULTS =====")
    for r in results:
        print(r)
    passed = sum(1 for r in results if r.startswith("✅"))
    print(f"\n{passed}/{len(results)} tests passed")


run_tests()