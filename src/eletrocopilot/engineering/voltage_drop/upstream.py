"""Declared upstream voltage drop; no electrical calculation is performed."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.domain.numeric_safety import (
    coerce_safe_decimal,
    validate_positive_safe_decimal,
)
from eletrocopilot.domain.validation import validate_required_text
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    dividir_circuitos_residenciais,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.currents.connection_voltage import (
    resolver_tensao_ligacao_circuito,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.canonical import canonical_sha256

CONTEXT_VERSION = "1.0"


class UpstreamVoltageDropSource(StrEnum):
    MEDICAO = "medicao"
    CALCULO_EXTERNO = "calculo_externo"
    ESTIMATIVA_INFORMADA = "estimativa_informada"


class UpstreamVoltageDropState(StrEnum):
    NAO_INFORMADO = "nao_informado"
    ATUAL = "entrada_atual"
    REVISAR = "requer_revisao"
    CIRCUITO_AUSENTE = "circuito_ausente"


def _supported(connection: LigacaoCircuito) -> bool:
    return (
        len(connection.fases_utilizadas) == 1 and connection.neutro_utilizado
    ) or (len(connection.fases_utilizadas) == 2 and not connection.neutro_utilizado)


@dataclass(frozen=True, slots=True)
class UpstreamVoltageDropContext:
    """Reviewed circuit identity, not an authentication credential."""

    identificacao_circuito: str
    assinatura_contexto: str
    ligacao: LigacaoCircuito
    tensao_referencia_v: Decimal
    versao_assinatura: str = CONTEXT_VERSION

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "identificacao_circuito",
            validate_required_text(
                self.identificacao_circuito, "identificacao_circuito"
            ),
        )
        if self.versao_assinatura != CONTEXT_VERSION:
            raise ValueError("Versão de assinatura não suportada.")
        if not isinstance(self.assinatura_contexto, str) or not re.fullmatch(
            r"[0-9a-f]{64}", self.assinatura_contexto
        ):
            raise ValueError("Assinatura de contexto inválida.")
        if not isinstance(self.ligacao, LigacaoCircuito) or not _supported(
            self.ligacao
        ):
            raise ValueError("Somente ligações 1F+N e 2F sem neutro são suportadas.")
        if not isinstance(self.tensao_referencia_v, Decimal):
            raise ValueError("Tensão de referência deve ser Decimal.")
        validate_positive_safe_decimal(self.tensao_referencia_v)


@dataclass(frozen=True, slots=True)
class UpstreamVoltageDropDeclaration:
    """Immutable external input. A large raw value is retained for review."""

    contexto: UpstreamVoltageDropContext
    queda_v: Decimal
    origem_percurso: str
    destino_percurso: str
    tipo_informacao: UpstreamVoltageDropSource
    fonte: str
    revisao_fonte: str
    data_referencia: date
    justificativa_uso: str

    def __post_init__(self) -> None:
        if not isinstance(self.contexto, UpstreamVoltageDropContext):
            raise ValueError("Contexto de referência obrigatório.")
        if not isinstance(self.queda_v, Decimal):
            raise ValueError("Queda a montante deve ser Decimal.")
        coerce_safe_decimal(self.queda_v)
        if self.queda_v < 0:
            raise ValueError("Queda a montante não pode ser negativa.")
        for name in (
            "origem_percurso",
            "destino_percurso",
            "fonte",
            "revisao_fonte",
            "justificativa_uso",
        ):
            object.__setattr__(
                self, name, validate_required_text(getattr(self, name), name)
            )
        if not isinstance(self.tipo_informacao, UpstreamVoltageDropSource):
            raise ValueError("Tipo de informação obrigatório.")
        if type(self.data_referencia) is not date:
            raise ValueError("Data de referência deve ser uma data de calendário.")


def _composition_by_id(division: CircuitDivisionResult) -> dict[str, str]:
    identities = {
        item.identificacao: criar_assinatura_composicao_circuito(item)
        for item in division.circuitos
    }
    if len(identities) != len(division.circuitos):
        raise EngineeringCalculationError("Divisão contém circuitos duplicados.")
    return identities


def construir_contexto_queda_montante(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
    identificacao_circuito: str,
) -> UpstreamVoltageDropContext:
    """Resolve the current manual connection without calling drop or current math."""
    if not isinstance(divisao, CircuitDivisionResult):
        raise EngineeringCalculationError("Divisão de circuitos inválida.")
    identifier = validate_required_text(
        identificacao_circuito, "identificacao_circuito"
    )
    compositions = _composition_by_id(divisao)
    # The project is mutable. Do not accept old derived circuit membership.
    current = dividir_circuitos_residenciais(divisao.projeto)
    if compositions != _composition_by_id(current):
        raise EngineeringCalculationError("Divisão de circuitos desatualizada.")
    if identifier not in compositions:
        raise EngineeringCalculationError("Circuito ausente.")
    supply = divisao.projeto.sistema_alimentacao
    if supply is None or plano is None:
        raise EngineeringCalculationError("Alimentação e plano manual obrigatórios.")
    if not plano_ligacoes_esta_atualizado(plano, divisao=current, sistema=supply):
        raise EngineeringCalculationError("Plano manual desatualizado.")
    connection = next(
        (
            a.ligacao
            for a in plano.associacoes
            if a.identificacao_circuito == identifier
        ),
        None,
    )
    if connection is None or not _supported(connection):
        raise EngineeringCalculationError(
            "Ligação manual atual e suportada obrigatória."
        )
    return _build_context(identifier, compositions[identifier], supply, connection)


def _build_context(
    identifier: str,
    composition: str,
    supply: SistemaAlimentacao,
    connection: LigacaoCircuito,
) -> UpstreamVoltageDropContext:
    voltage = resolver_tensao_ligacao_circuito(
        ligacao=connection, sistema=supply
    ).tensao.valor
    signature = canonical_sha256(
        {
            "context_version": CONTEXT_VERSION,
            "circuit": identifier,
            "composition": composition,
            "supply": {
                "phases": supply.fases_disponiveis,
                "neutral": supply.neutro_disponivel,
                "voltage_ln": (
                    supply.tensao_fase_neutro_v.valor
                    if supply.tensao_fase_neutro_v is not None
                    else None
                ),
                "voltage_ll": (
                    supply.tensao_fase_fase_v.valor
                    if supply.tensao_fase_fase_v is not None
                    else None
                ),
                "origin": supply.origem_dados,
            },
            "connection": {
                "phases": connection.fases_utilizadas,
                "neutral": connection.neutro_utilizado,
            },
            "reference_voltage_v": voltage,
        }
    )
    return UpstreamVoltageDropContext(identifier, signature, connection, voltage)


def validar_salvamento_queda_montante(
    declaracao: UpstreamVoltageDropDeclaration,
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
    contexto_revisado: bool,
    assinatura_revisada: str,
) -> UpstreamVoltageDropDeclaration:
    """Require explicit review of the exact current context before saving."""
    if not isinstance(declaracao, UpstreamVoltageDropDeclaration):
        raise ValueError("Declaração inválida.")
    if contexto_revisado is not True:
        raise ValueError("Confirmação explícita do contexto obrigatória.")
    actual = construir_contexto_queda_montante(
        divisao,
        plano=plano,
        identificacao_circuito=declaracao.contexto.identificacao_circuito,
    )
    if (
        declaracao.contexto != actual
        or assinatura_revisada != actual.assinatura_contexto
    ):
        raise ValueError("Contexto alterado; revise e confirme novamente.")
    return declaracao


def consultar_queda_montante(
    identificacao_circuito: str,
    declaracoes: tuple[UpstreamVoltageDropDeclaration, ...],
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
) -> UpstreamVoltageDropState:
    """Classify a single declaration without altering the stored input."""
    return consultar_quedas_montante(
        declaracoes, divisao, plano=plano
    ).get(identificacao_circuito, UpstreamVoltageDropState.NAO_INFORMADO)


def consultar_quedas_montante(
    declaracoes: tuple[UpstreamVoltageDropDeclaration, ...],
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
) -> dict[str, UpstreamVoltageDropState]:
    """Classify all circuits and saved orphans with one division/plan check.

    Never run current or voltage-drop calculations. Rebuild the circuit division
    at most once to guard against mutation of the underlying project.
    """
    if not isinstance(declaracoes, tuple) or any(
        not isinstance(item, UpstreamVoltageDropDeclaration) for item in declaracoes
    ):
        raise ValueError("Coleção de declarações inválida.")
    by_id = {item.contexto.identificacao_circuito: item for item in declaracoes}
    if len(by_id) != len(declaracoes):
        raise ValueError("Declarações duplicadas para o mesmo circuito.")
    states = dict.fromkeys(by_id, UpstreamVoltageDropState.REVISAR)
    if not isinstance(divisao, CircuitDivisionResult):
        return states
    try:
        compositions = _composition_by_id(divisao)
        states.update(
            {
                key: UpstreamVoltageDropState.NAO_INFORMADO
                for key in compositions
                if key not in by_id
            }
        )
        if not by_id:
            return states
        current = dividir_circuitos_residenciais(divisao.projeto)
        current_compositions = _composition_by_id(current)
        for key in by_id:
            if key not in compositions and key not in current_compositions:
                states[key] = UpstreamVoltageDropState.CIRCUITO_AUSENTE
        supply = divisao.projeto.sistema_alimentacao
        if (
            compositions != current_compositions
            or supply is None
            or plano is None
            or not plano_ligacoes_esta_atualizado(
                plano, divisao=current, sistema=supply
            )
        ):
            return states
    except EngineeringCalculationError:
        return states
    connections = {
        item.identificacao_circuito: item.ligacao for item in plano.associacoes
    }
    for key, declaration in by_id.items():
        connection = connections.get(key)
        if key not in compositions or connection is None or not _supported(connection):
            continue
        try:
            actual = _build_context(key, compositions[key], supply, connection)
        except EngineeringCalculationError:
            continue
        if (
            actual == declaration.contexto
            and declaration.queda_v < actual.tensao_referencia_v
        ):
            states[key] = UpstreamVoltageDropState.ATUAL
    return states
