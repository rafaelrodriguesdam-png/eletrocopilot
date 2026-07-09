"""Distribution board entity."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from eletrocopilot.domain.entities.circuito import Circuito
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.validation import (
    ensure_unique_ids,
    validate_entity_list,
    validate_optional_text,
    validate_required_text,
)


@dataclass(slots=True, kw_only=True)
class QuadroDistribuicao:
    """Represents a distribution board in the project.

    The board is a container for circuits. It does not size breakers, busbars,
    DR/DPS devices, or any other equipment in Fase 0.
    """

    nome: str
    circuitos: list[Circuito] = field(default_factory=list)
    localizacao: str | None = None
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.nome = validate_required_text(self.nome, "nome do quadro")
        self.circuitos = validate_entity_list(
            self.circuitos,
            Circuito,
            "circuitos do quadro",
        )
        ensure_unique_ids(self.circuitos, "circuitos do quadro")
        self.localizacao = validate_optional_text(self.localizacao, "localizacao")

    def adicionar_circuito(self, circuito: Circuito) -> None:
        """Add a circuit to the distribution board."""

        if not isinstance(circuito, Circuito):
            msg = "circuito deve ser uma instancia de Circuito."
            raise DomainValidationError(msg)

        if any(item.id == circuito.id for item in self.circuitos):
            msg = "circuito ja esta cadastrado no quadro."
            raise DomainValidationError(msg)

        self.circuitos.append(circuito)
