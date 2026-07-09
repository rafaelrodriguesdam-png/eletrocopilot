"""Small validation helpers shared by domain entities."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Protocol
from uuid import UUID

from eletrocopilot.domain.exceptions import DomainValidationError


class HasId(Protocol):
    """Protocol for domain objects that expose an UUID identifier."""

    id: UUID


def validate_required_text(
    value: object,
    field_name: str,
    *,
    max_length: int = 120,
) -> str:
    """Normalize and validate a required text field."""

    if not isinstance(value, str):
        msg = f"{field_name} deve ser um texto."
        raise DomainValidationError(msg)

    normalized = value.strip()
    if not normalized:
        msg = f"{field_name} nao pode ser vazio."
        raise DomainValidationError(msg)

    if len(normalized) > max_length:
        msg = f"{field_name} deve ter no maximo {max_length} caracteres."
        raise DomainValidationError(msg)

    return normalized


def validate_optional_text(
    value: object,
    field_name: str,
    *,
    max_length: int = 500,
) -> str | None:
    """Normalize and validate an optional text field."""

    if value is None:
        return None

    normalized = validate_required_text(value, field_name, max_length=max_length)
    return normalized


def validate_positive_decimal(value: object, field_name: str) -> Decimal:
    """Validate a finite decimal value greater than zero."""

    decimal_value = _to_decimal(value, field_name)
    if decimal_value <= 0:
        msg = f"{field_name} deve ser maior que zero."
        raise DomainValidationError(msg)

    return decimal_value


def validate_positive_int(value: object, field_name: str) -> int:
    """Validate an integer value greater than zero."""

    if isinstance(value, bool) or not isinstance(value, int):
        msg = f"{field_name} deve ser um inteiro."
        raise DomainValidationError(msg)

    if value <= 0:
        msg = f"{field_name} deve ser maior que zero."
        raise DomainValidationError(msg)

    return value


def validate_enum[EnumT: Enum](
    value: object,
    enum_type: type[EnumT],
    field_name: str,
) -> EnumT:
    """Validate and coerce a value to a domain enum."""

    try:
        return value if isinstance(value, enum_type) else enum_type(value)
    except (TypeError, ValueError) as exc:
        msg = f"{field_name} possui valor invalido."
        raise DomainValidationError(msg) from exc


def validate_entity_list[T](
    value: object,
    expected_type: type[T],
    field_name: str,
) -> list[T]:
    """Validate a collection containing only the expected entity type."""

    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        msg = f"{field_name} deve ser uma sequencia de entidades."
        raise DomainValidationError(msg)

    items: list[T] = []
    for item in value:
        if not isinstance(item, expected_type):
            msg = f"{field_name} contem entidade invalida."
            raise DomainValidationError(msg)
        items.append(item)

    return items


def validate_instance[T](value: object, expected_type: type[T], field_name: str) -> T:
    """Validate that a value is an instance of the expected type."""

    if not isinstance(value, expected_type):
        msg = f"{field_name} deve ser uma instancia de {expected_type.__name__}."
        raise DomainValidationError(msg)

    return value


def ensure_unique_ids(items: Sequence[HasId], field_name: str) -> None:
    """Ensure entities in a collection do not share the same identifier."""

    seen: set[UUID] = set()
    for item in items:
        if item.id in seen:
            msg = f"{field_name} contem identificadores duplicados."
            raise DomainValidationError(msg)
        seen.add(item.id)


def validate_aware_datetime(value: object, field_name: str) -> datetime:
    """Validate a timezone-aware datetime value."""

    if not isinstance(value, datetime):
        msg = f"{field_name} deve ser uma data e hora."
        raise DomainValidationError(msg)

    if value.tzinfo is None or value.utcoffset() is None:
        msg = f"{field_name} deve conter timezone."
        raise DomainValidationError(msg)

    return value


def _to_decimal(value: object, field_name: str) -> Decimal:
    if isinstance(value, bool):
        msg = f"{field_name} deve ser numerico."
        raise DomainValidationError(msg)

    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        msg = f"{field_name} deve ser numerico."
        raise DomainValidationError(msg) from exc

    if not decimal_value.is_finite():
        msg = f"{field_name} deve ser finito."
        raise DomainValidationError(msg)

    return decimal_value
