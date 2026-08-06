"""Project entity."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from eletrocopilot.domain.entities.ambiente import Ambiente
from eletrocopilot.domain.entities.quadro_distribuicao import QuadroDistribuicao
from eletrocopilot.domain.entities.sistema_alimentacao import SistemaAlimentacao
from eletrocopilot.domain.enums import TipoProjeto
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.validation import (
    ensure_unique_ids,
    validate_aware_datetime,
    validate_entity_list,
    validate_enum,
    validate_instance,
    validate_optional_text,
    validate_required_text,
)
from eletrocopilot.domain.value_objects import TensaoV


@dataclass(slots=True, kw_only=True)
class Projeto:
    """Represents a residential electrical project workspace.

    The project aggregates environments and, later, distribution boards,
    circuits, calculation ledgers, and reports. In Fase 0 it only protects basic
    structural invariants.
    """

    nome: str
    tipo: TipoProjeto = TipoProjeto.RESIDENCIAL
    ambientes: list[Ambiente] = field(default_factory=list)
    quadro_distribuicao: QuadroDistribuicao | None = None
    tensao_padrao_v: TensaoV | None = None
    sistema_alimentacao: SistemaAlimentacao | None = None
    descricao: str | None = None
    criado_em: datetime = field(default_factory=lambda: datetime.now(UTC))
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.nome = validate_required_text(self.nome, "nome do projeto")
        self.tipo = validate_enum(self.tipo, TipoProjeto, "tipo do projeto")
        self.ambientes = validate_entity_list(
            self.ambientes,
            Ambiente,
            "ambientes do projeto",
        )
        ensure_unique_ids(self.ambientes, "ambientes do projeto")

        if self.quadro_distribuicao is not None and not isinstance(
            self.quadro_distribuicao,
            QuadroDistribuicao,
        ):
            msg = "quadro_distribuicao deve ser uma instancia de QuadroDistribuicao."
            raise DomainValidationError(msg)

        if self.tensao_padrao_v is not None:
            self.tensao_padrao_v = validate_instance(
                self.tensao_padrao_v,
                TensaoV,
                "tensao padrao do projeto",
            )

        if self.sistema_alimentacao is not None:
            self.sistema_alimentacao = validate_instance(
                self.sistema_alimentacao,
                SistemaAlimentacao,
                "sistema de alimentacao do projeto",
            )
            if (
                self.tensao_padrao_v is not None
                and self.tensao_padrao_v
                not in self.sistema_alimentacao.tensoes_disponiveis
            ):
                raise DomainValidationError(
                    "tensao padrao do projeto deve estar entre as tensoes "
                    "disponiveis no sistema de alimentacao."
                )

        self.descricao = validate_optional_text(self.descricao, "descricao do projeto")
        self.criado_em = validate_aware_datetime(self.criado_em, "criado_em")

    def adicionar_ambiente(self, ambiente: Ambiente) -> None:
        """Add an environment to the project."""

        if not isinstance(ambiente, Ambiente):
            msg = "ambiente deve ser uma instancia de Ambiente."
            raise DomainValidationError(msg)

        if any(item.id == ambiente.id for item in self.ambientes):
            msg = "ambiente ja esta cadastrado no projeto."
            raise DomainValidationError(msg)

        self.ambientes.append(ambiente)

    def definir_quadro_distribuicao(self, quadro: QuadroDistribuicao) -> None:
        """Assign the distribution board for the project."""

        if not isinstance(quadro, QuadroDistribuicao):
            msg = "quadro deve ser uma instancia de QuadroDistribuicao."
            raise DomainValidationError(msg)

        self.quadro_distribuicao = quadro
