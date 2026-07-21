"""Load entity."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import (
    LoadQuantitySafetyError,
    validate_load_quantity,
)
from eletrocopilot.domain.validation import (
    validate_enum,
    validate_instance,
    validate_optional_text,
    validate_required_text,
)
from eletrocopilot.domain.value_objects import PotenciaVA, TensaoV


@dataclass(slots=True, kw_only=True)
class Carga:
    """Represents a load declared by the professional.

    ``potencia_va`` is the unit apparent power of one load item. ``quantidade``
    is the number of equal units declared by the professional, so the declared
    total apparent power is ``potencia_va * quantidade``.

    The entity validates only structural invariants. It does not calculate
    demand, current, conductor section, or any ABNT NBR 5410 rule.
    """

    nome: str
    tipo: TipoCarga
    potencia_va: PotenciaVA
    quantidade: int = 1
    tensao_v: TensaoV | None = None
    descricao: str | None = None
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.nome = validate_required_text(self.nome, "nome da carga")
        self.tipo = validate_enum(self.tipo, TipoCarga, "tipo da carga")
        self.potencia_va = validate_instance(
            self.potencia_va,
            PotenciaVA,
            "potencia da carga",
        )
        try:
            self.quantidade = validate_load_quantity(self.quantidade)
        except LoadQuantitySafetyError as exc:
            raise DomainValidationError(str(exc)) from exc

        if self.tensao_v is not None:
            self.tensao_v = validate_instance(
                self.tensao_v,
                TensaoV,
                "tensao da carga",
            )

        self.descricao = validate_optional_text(self.descricao, "descricao da carga")

    def potencia_total_va(self) -> PotenciaVA:
        """Return the declared total apparent power for this load."""

        return PotenciaVA(self.potencia_va.valor * self.quantidade)
