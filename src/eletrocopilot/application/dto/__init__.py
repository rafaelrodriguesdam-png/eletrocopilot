"""DTOs exchanged between presentation, AI adapters, and application use cases."""

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.carga_dto import CargaDTO
from eletrocopilot.application.dto.projeto_dto import ProjetoDTO
from eletrocopilot.application.dto.sistema_alimentacao_dto import SistemaAlimentacaoDTO

__all__ = [
    "AmbienteDTO",
    "CargaDTO",
    "ProjetoDTO",
    "SistemaAlimentacaoDTO",
]
