"""Byte-exact hash for a rendered report artifact."""

from hashlib import sha256


def report_file_hash(content: bytes) -> str:
    """Return SHA-256 for the exact bytes received, without canonicalization."""

    if not isinstance(content, bytes):
        raise TypeError("content deve ser bytes.")
    return sha256(content).hexdigest()


__all__ = ["report_file_hash"]
