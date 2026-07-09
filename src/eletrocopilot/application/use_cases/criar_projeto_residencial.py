"""Use case for creating a residential project."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.carga_dto import CargaDTO
from eletrocopilot.application.dto.projeto_dto import ProjetoDTO
from eletrocopilot.domain.entities.ambiente import Ambiente
from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.entities.projeto import Projeto
from eletrocopilot.domain.enums import TipoProjeto
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA, TensaoV


@dataclass(frozen=True, slots=True)
class CriarProjetoResidencial:
    """Create a residential project entity from a validated DTO.

    This use case performs orchestration only. It does not persist data, call AI,
    or execute engineering calculations.
    """

    def executar(self, dto: ProjetoDTO) -> Projeto:
        """Create and return a project entity."""

        if not isinstance(dto, ProjetoDTO):
            msg = "dto deve ser uma instancia de ProjetoDTO."
            raise TypeError(msg)

        ambientes = [self._criar_ambiente(item) for item in dto.ambientes]
        return Projeto(
            nome=dto.nome,
            tipo=TipoProjeto.RESIDENCIAL,
            ambientes=ambientes,
            tensao_padrao_v=(
                TensaoV(dto.tensao_padrao_v)
                if dto.tensao_padrao_v is not None
                else None
            ),
            descricao=dto.descricao,
        )

    @staticmethod
    def _criar_ambiente(dto: AmbienteDTO) -> Ambiente:
        cargas = [CriarProjetoResidencial._criar_carga(item) for item in dto.cargas]
        return Ambiente(
            nome=dto.nome,
            area_m2=AreaM2(dto.area_m2),
            tipo=dto.tipo,
            perimetro_m=(
                PerimetroM(dto.perimetro_m) if dto.perimetro_m is not None else None
            ),
            cargas=cargas,
            descricao=dto.descricao,
        )

    @staticmethod
    def _criar_carga(dto: CargaDTO) -> Carga:
        return Carga(
            nome=dto.nome,
            tipo=dto.tipo,
            potencia_va=PotenciaVA(dto.potencia_va),
            quantidade=dto.quantidade,
            tensao_v=TensaoV(dto.tensao_v) if dto.tensao_v is not None else None,
            descricao=dto.descricao,
        )
