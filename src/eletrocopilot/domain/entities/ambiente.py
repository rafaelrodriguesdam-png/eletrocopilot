"""Environment entity."""

from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.enums import TipoAmbiente
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import (
    LoadQuantitySafetyError,
    validate_load_quantity,
)
from eletrocopilot.domain.validation import (
    ensure_unique_ids,
    validate_entity_list,
    validate_enum,
    validate_instance,
    validate_optional_text,
    validate_required_text,
)
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM


@dataclass(slots=True, kw_only=True)
class Ambiente:
    """Represents a residential environment in the electrical project.

    The entity groups physical room data and declared loads. It does not infer
    minimum lighting, outlets, or any other normative requirement in Fase 0.
    """

    nome: str
    area_m2: AreaM2
    tipo: TipoAmbiente = TipoAmbiente.OUTRO
    perimetro_m: PerimetroM | None = None
    cargas: list[Carga] = field(default_factory=list)
    descricao: str | None = None
    quantidade_pontos_tug_prevista: int | None = None
    justificativa_analogia: str | None = None
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.nome = validate_required_text(self.nome, "nome do ambiente")
        self.tipo = validate_enum(self.tipo, TipoAmbiente, "tipo do ambiente")
        self.area_m2 = validate_instance(self.area_m2, AreaM2, "area do ambiente")

        if self.perimetro_m is not None:
            self.perimetro_m = validate_instance(
                self.perimetro_m,
                PerimetroM,
                "perimetro do ambiente",
            )

        self.cargas = validate_entity_list(self.cargas, Carga, "cargas do ambiente")
        ensure_unique_ids(self.cargas, "cargas do ambiente")
        self.descricao = validate_optional_text(self.descricao, "descricao do ambiente")
        if self.quantidade_pontos_tug_prevista is not None:
            try:
                self.quantidade_pontos_tug_prevista = validate_load_quantity(
                    self.quantidade_pontos_tug_prevista
                )
            except LoadQuantitySafetyError as exc:
                raise DomainValidationError(
                    "quantidade de pontos TUG prevista deve ser um inteiro positivo "
                    "dentro do limite operacional."
                ) from exc
        if isinstance(self.justificativa_analogia, str):
            self.justificativa_analogia = self.justificativa_analogia.strip() or None
        self.justificativa_analogia = validate_optional_text(
            self.justificativa_analogia, "justificativa de analogia"
        )

    def adicionar_carga(self, carga: Carga) -> None:
        """Add a declared load to the environment."""

        if not isinstance(carga, Carga):
            msg = "carga deve ser uma instancia de Carga."
            raise DomainValidationError(msg)

        if any(item.id == carga.id for item in self.cargas):
            msg = "carga ja esta cadastrada no ambiente."
            raise DomainValidationError(msg)

        self.cargas.append(carga)
