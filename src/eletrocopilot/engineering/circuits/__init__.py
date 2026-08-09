"""Deterministic circuit division algorithms."""

from eletrocopilot.engineering.circuits.connections import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_assinatura_divisao_circuitos,
    criar_assinatura_sistema_alimentacao,
    criar_plano_ligacoes_circuitos,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.circuits.residential import (
    CircuitDivisionResult,
    CircuitLoad,
    SuggestedCircuit,
    dividir_circuitos_residenciais,
)

__all__ = [
    "AssociacaoLigacaoCircuito",
    "CircuitDivisionResult",
    "CircuitLoad",
    "PlanoLigacoesCircuitos",
    "SuggestedCircuit",
    "criar_assinatura_divisao_circuitos",
    "criar_assinatura_sistema_alimentacao",
    "criar_plano_ligacoes_circuitos",
    "dividir_circuitos_residenciais",
    "plano_ligacoes_esta_atualizado",
]
