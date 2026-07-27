"""Deterministic canonical representation for provenance hashes.

This module defines the project-specific canonical format version 1. It is not
an implementation of RFC 8785 and intentionally performs no Unicode
normalization.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from decimal import Decimal
from enum import Enum
from hashlib import sha256

from eletrocopilot.domain.numeric_safety import coerce_safe_decimal


class CanonicalizationError(ValueError):
    """Raised when a value cannot participate in the canonical format."""


def canonical_decimal(value: Decimal) -> str:
    """Return one fixed, scale-independent representation of a safe Decimal."""

    try:
        safe_value = coerce_safe_decimal(value)
    except ValueError as exc:
        raise CanonicalizationError(
            "Decimal deve ser finito e estar na faixa computacional segura."
        ) from exc

    if safe_value.is_zero():
        return "0"

    fixed = format(safe_value, "f")
    if "." not in fixed:
        return fixed
    return fixed.rstrip("0").rstrip(".")


def canonical_json_bytes(value: object) -> bytes:
    """Serialize a supported value to deterministic UTF-8 JSON bytes."""

    normalized = _normalize(value)
    try:
        serialized = json.dumps(
            normalized,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise CanonicalizationError("valor nao pode ser serializado.") from exc
    return serialized.encode("utf-8")


def canonical_sha256(value: object) -> str:
    """Return the lowercase SHA-256 digest of a canonical value."""

    return sha256(canonical_json_bytes(value)).hexdigest()


def _normalize(value: object) -> object:
    if value is None:
        return None

    if isinstance(value, Enum):
        return _normalize(value.value)

    if isinstance(value, bool):
        return value

    if isinstance(value, Decimal):
        return canonical_decimal(value)

    if isinstance(value, int):
        try:
            coerce_safe_decimal(value)
        except ValueError as exc:
            raise CanonicalizationError(
                "inteiro esta fora da faixa computacional segura."
            ) from exc
        return value

    if isinstance(value, float):
        raise CanonicalizationError("float nao e permitido no formato canonico.")

    if isinstance(value, str):
        return value

    if isinstance(value, Mapping):
        normalized_mapping: dict[str, object] = {}
        for key, item in value.items():
            if type(key) is not str:
                raise CanonicalizationError("chaves de mappings devem ser strings.")
            normalized_mapping[key] = _normalize(item)
        return normalized_mapping

    if isinstance(value, list | tuple):
        return [_normalize(item) for item in value]

    if isinstance(value, set | frozenset):
        normalized_items = [_normalize(item) for item in value]
        return sorted(normalized_items, key=_normalized_sort_key)

    raise CanonicalizationError(
        f"tipo nao suportado no formato canonico: {type(value).__name__}."
    )


def _normalized_sort_key(value: object) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
