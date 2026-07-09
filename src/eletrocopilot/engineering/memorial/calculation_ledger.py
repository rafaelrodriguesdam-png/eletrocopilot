"""Calculation ledger models.

The ledger records how future deterministic calculations were produced. It is a
traceability structure only: no electrical calculation is implemented here.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from typing import Protocol
from uuid import UUID, uuid4

from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.validation import (
    validate_aware_datetime,
    validate_optional_text,
    validate_required_text,
)


class QuantityLike(Protocol):
    """Protocol implemented by physical quantity value objects."""

    @property
    def valor(self) -> Decimal:
        """Return the numeric value."""

    @property
    def unidade(self) -> str:
        """Return the physical unit."""


@dataclass(frozen=True, slots=True)
class LedgerValue:
    """Named value recorded as a calculation input or result."""

    nome: str
    valor: Decimal | str
    unidade: str | None = None
    descricao: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "nome", validate_required_text(self.nome, "nome"))
        object.__setattr__(self, "valor", _validate_ledger_value(self.valor))

        unidade = validate_optional_text(self.unidade, "unidade", max_length=30)
        object.__setattr__(self, "unidade", unidade)

        descricao = validate_optional_text(self.descricao, "descricao")
        object.__setattr__(self, "descricao", descricao)

    @classmethod
    def from_quantity(
        cls,
        nome: str,
        quantity: QuantityLike,
        *,
        descricao: str | None = None,
    ) -> LedgerValue:
        """Create a ledger value from a physical quantity object."""

        return cls(
            nome=nome,
            valor=quantity.valor,
            unidade=quantity.unidade,
            descricao=descricao,
        )

    @classmethod
    def from_integer(
        cls,
        nome: str,
        value: int,
        *,
        unidade: str | None = None,
        descricao: str | None = None,
    ) -> LedgerValue:
        """Create a numeric ledger value from a dimensionless integer."""

        if isinstance(value, bool) or not isinstance(value, int):
            msg = "value deve ser um inteiro."
            raise DomainValidationError(msg)

        return cls(
            nome=nome,
            valor=Decimal(value),
            unidade=unidade,
            descricao=descricao,
        )


@dataclass(frozen=True, slots=True)
class Formula:
    """Formula representation used for traceability."""

    expressao: str
    variaveis: tuple[str, ...] = ()
    descricao: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "expressao",
            validate_required_text(
                self.expressao,
                "expressao da formula",
                max_length=300,
            ),
        )
        object.__setattr__(
            self,
            "variaveis",
            _validate_text_tuple(self.variaveis, "variaveis da formula"),
        )
        object.__setattr__(
            self,
            "descricao",
            validate_optional_text(self.descricao, "descricao da formula"),
        )


@dataclass(frozen=True, slots=True)
class AppliedRule:
    """Rule, standard clause, policy, or assumption applied to a step.

    This model stores references only. It does not embed copyrighted standard
    text or implement normative logic.
    """

    codigo: str
    fonte: str
    titulo: str | None = None
    versao: str | None = None
    edicao_fonte: str | None = None
    justificativa: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "codigo",
            validate_required_text(self.codigo, "codigo"),
        )
        object.__setattr__(self, "fonte", validate_required_text(self.fonte, "fonte"))
        object.__setattr__(
            self,
            "titulo",
            validate_optional_text(self.titulo, "titulo"),
        )
        object.__setattr__(
            self,
            "versao",
            validate_optional_text(self.versao, "versao"),
        )
        object.__setattr__(
            self,
            "edicao_fonte",
            validate_optional_text(self.edicao_fonte, "edicao da fonte"),
        )
        object.__setattr__(
            self,
            "justificativa",
            validate_optional_text(self.justificativa, "justificativa"),
        )


@dataclass(frozen=True, slots=True)
class CalculationStep:
    """Single auditable calculation or technical reasoning step."""

    titulo: str
    entradas: tuple[LedgerValue, ...]
    justificativa_tecnica: str
    formula: Formula | None = None
    regras_aplicadas: tuple[AppliedRule, ...] = ()
    resultado: LedgerValue | None = None
    observacoes: str | None = None
    criado_em: datetime = field(default_factory=lambda: datetime.now(UTC))
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "titulo",
            validate_required_text(self.titulo, "titulo do passo"),
        )
        object.__setattr__(
            self,
            "entradas",
            _validate_object_tuple(self.entradas, LedgerValue, "entradas"),
        )
        object.__setattr__(
            self,
            "justificativa_tecnica",
            validate_required_text(
                self.justificativa_tecnica,
                "justificativa tecnica",
                max_length=1000,
            ),
        )

        if self.formula is not None and not isinstance(self.formula, Formula):
            msg = "formula deve ser uma instancia de Formula."
            raise DomainValidationError(msg)

        object.__setattr__(
            self,
            "regras_aplicadas",
            _validate_object_tuple(
                self.regras_aplicadas,
                AppliedRule,
                "regras aplicadas",
            ),
        )

        if self.resultado is not None and not isinstance(self.resultado, LedgerValue):
            msg = "resultado deve ser uma instancia de LedgerValue."
            raise DomainValidationError(msg)

        object.__setattr__(
            self,
            "observacoes",
            validate_optional_text(self.observacoes, "observacoes"),
        )
        object.__setattr__(
            self,
            "criado_em",
            validate_aware_datetime(self.criado_em, "criado_em"),
        )


@dataclass(frozen=True, slots=True)
class CalculationLedger:
    """Immutable collection of auditable calculation steps."""

    contexto: str
    passos: tuple[CalculationStep, ...] = ()
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "contexto",
            validate_required_text(self.contexto, "contexto do ledger"),
        )
        object.__setattr__(
            self,
            "passos",
            _validate_object_tuple(self.passos, CalculationStep, "passos"),
        )
        _ensure_unique_step_ids(self.passos)

    def with_step(self, step: CalculationStep) -> CalculationLedger:
        """Return a new ledger containing the given step."""

        if not isinstance(step, CalculationStep):
            msg = "step deve ser uma instancia de CalculationStep."
            raise DomainValidationError(msg)

        return CalculationLedger(
            contexto=self.contexto,
            passos=(*self.passos, step),
            id=self.id,
        )


def _validate_ledger_value(value: object) -> Decimal | str:
    if isinstance(value, bool):
        msg = "valor do ledger deve ser decimal ou texto."
        raise DomainValidationError(msg)

    if isinstance(value, str):
        return validate_required_text(value, "valor do ledger", max_length=500)

    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        msg = "valor do ledger deve ser decimal ou texto."
        raise DomainValidationError(msg) from exc

    if not decimal_value.is_finite():
        msg = "valor do ledger deve ser finito."
        raise DomainValidationError(msg)

    return decimal_value


def _validate_text_tuple(values: Iterable[object], field_name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        msg = f"{field_name} deve ser uma sequencia de textos."
        raise DomainValidationError(msg)

    return tuple(
        validate_required_text(value, field_name, max_length=120) for value in values
    )


def _validate_object_tuple[T](
    values: Iterable[object],
    expected_type: type[T],
    field_name: str,
) -> tuple[T, ...]:
    if isinstance(values, (str, bytes)):
        msg = f"{field_name} deve ser uma sequencia."
        raise DomainValidationError(msg)

    validated: list[T] = []
    for value in values:
        if not isinstance(value, expected_type):
            msg = f"{field_name} contem item invalido."
            raise DomainValidationError(msg)
        validated.append(value)

    return tuple(validated)


def _ensure_unique_step_ids(steps: tuple[CalculationStep, ...]) -> None:
    seen: set[UUID] = set()
    for step in steps:
        if step.id in seen:
            msg = "passos contem identificadores duplicados."
            raise DomainValidationError(msg)
        seen.add(step.id)
