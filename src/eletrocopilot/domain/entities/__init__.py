"""Domain entities."""

from eletrocopilot.domain.entities.ambiente import Ambiente
from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.entities.circuito import Circuito
from eletrocopilot.domain.entities.criterios_instalacao import (
    CriteriosInstalacaoCondutor,
)
from eletrocopilot.domain.entities.ligacao_circuito import LigacaoCircuito
from eletrocopilot.domain.entities.projeto import Projeto
from eletrocopilot.domain.entities.quadro_distribuicao import QuadroDistribuicao
from eletrocopilot.domain.entities.sistema_alimentacao import (
    SistemaAlimentacao,
)

__all__ = [
    "Ambiente",
    "Carga",
    "Circuito",
    "CriteriosInstalacaoCondutor",
    "LigacaoCircuito",
    "Projeto",
    "QuadroDistribuicao",
    "SistemaAlimentacao",
]
