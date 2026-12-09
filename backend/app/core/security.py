"""
Password hashing utilities.

bcrypt is used directly (instead of going through passlib) to avoid known
compatibility issues between passlib and modern bcrypt releases, and to
keep the hashing logic small, explicit, and easy to audit.
"""

import bcrypt

_BCRYPT_ROUNDS = 12
# bcrypt only uses the first 72 bytes. bcrypt<5 silently truncated longer
# input; bcrypt>=5 raises ValueError instead (-> HTTP 500 on register). The
# input is truncated explicitly so both versions hash/verify identically.
_BCRYPT_MAX_BYTES = 72


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password for storage."""
    password_bytes = plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    salt = bcrypt.gensalt(rounds=_BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES], password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False
