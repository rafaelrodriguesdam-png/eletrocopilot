"""Circuit entity."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.validation import (
    ensure_unique_ids,
    validate_entity_list,
    validate_optional_text,
    validate_required_text,
)


@dataclass(slots=True, kw_only=True)
class Circuito:
    """Represents a logical circuit grouping declared loads.

    This entity only stores circuit composition. It does not calculate current,
    cable section, protection device, or voltage drop in Fase 0.
    """

    nome: str
    cargas: list[Carga] = field(default_factory=list)
    descricao: str | None = None
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.nome = validate_required_text(self.nome, "nome do circuito")
        self.cargas = validate_entity_list(self.cargas, Carga, "cargas do circuito")
        ensure_unique_ids(self.cargas, "cargas do circuito")
        self.descricao = validate_optional_text(self.descricao, "descricao do circuito")

    def adicionar_carga(self, carga: Carga) -> None:
        """Add a declared load to the circuit."""

        if not isinstance(carga, Carga):
            msg = "carga deve ser uma instancia de Carga."
            raise DomainValidationError(msg)

        if any(item.id == carga.id for item in self.cargas):
            msg = "carga ja esta cadastrada no circuito."
            raise DomainValidationError(msg)

        self.cargas.append(carga)
