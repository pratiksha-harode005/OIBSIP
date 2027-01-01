"""Cryptographically secure password generation and strength evaluation."""

import secrets
import string

MIN_LENGTH = 8
MAX_LENGTH = 64
AMBIGUOUS_CHARS = frozenset("0Ol1I")
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?/\\|~"


def _filter_pool(chars: str, exclude_ambiguous: bool) -> str:
    """Return character pool with ambiguous characters removed if requested."""
    if not exclude_ambiguous:
        return chars
    return "".join(ch for ch in chars if ch not in AMBIGUOUS_CHARS)


def _secure_shuffle(items: list[str]) -> None:
    """Shuffle a list in place using Fisher-Yates and secrets.randbelow."""
    for i in range(len(items) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        items[i], items[j] = items[j], items[i]


def generate_password(
    length: int = 16,
    use_upper: bool = True,
    use_lower: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> str:
    """Generate a secure password containing at least one char per selected type."""
    if not (MIN_LENGTH <= length <= MAX_LENGTH):
        raise ValueError(f"Password length must be between {MIN_LENGTH} and {MAX_LENGTH}.")

    type_definitions = [
        (use_upper, string.ascii_uppercase),
        (use_lower, string.ascii_lowercase),
        (use_digits, string.digits),
        (use_symbols, SYMBOLS),
    ]

    selected_pools = [
        _filter_pool(chars, exclude_ambiguous)
        for enabled, chars in type_definitions
        if enabled
    ]

    if len(selected_pools) < 2:
        raise ValueError("Please select at least 2 character types.")

    # Guarantee at least one character from every selected character set.
    password_chars = [secrets.choice(pool) for pool in selected_pools]
    combined_pool = "".join(selected_pools)

    remaining = length - len(password_chars)
    password_chars.extend(secrets.choice(combined_pool) for _ in range(remaining))

    _secure_shuffle(password_chars)
    return "".join(password_chars)


def evaluate_strength(password: str, types_count: int) -> tuple[str, int]:
    """Return (strength_label, score_0_to_100) based on length and type variety."""
    if not password:
        return "Weak", 0

    length = len(password)
    if length < 10 or types_count < 2:
        score = min(35, max(15, length * 3))
        return "Weak", score

    if (length >= 14 and types_count >= 3) or (length >= 12 and types_count >= 4):
        score = min(100, 75 + (length - 12) + types_count * 3)
        return "Strong", score

    score = min(72, 45 + (length - 8) * 2 + types_count * 4)
    return "Medium", score
