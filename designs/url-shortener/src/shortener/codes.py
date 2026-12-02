ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)
_INDEX = {char: i for i, char in enumerate(ALPHABET)}


class InvalidCode(ValueError):
    """Raised when a string is not a valid base62 code."""


def get_b62_code(num: int) -> str:
    """Convert a non-negative number to a base62 string."""
    if num < 0:
        raise ValueError("num must be >= 0")

    if num == 0:
        return ALPHABET[0]

    result = []

    while num > 0:
        num, remainder = divmod(num, BASE)
        result.append(ALPHABET[remainder])

    return "".join(reversed(result))


def decode_b62_code(code: str) -> int:
    """Convert a base62 string back to its number (inverse of get_b62_code)."""
    if not code:
        raise InvalidCode("empty code")

    num = 0

    for char in code:
        if char not in _INDEX:
            raise InvalidCode(f"invalid character {char!r} in code")
        num = num * BASE + _INDEX[char]

    return num
