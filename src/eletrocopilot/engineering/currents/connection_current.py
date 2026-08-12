"""Calculate apparent current from an explicit supported circuit connection."""

from __future__ import annotations

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.domain.value_objects import CorrenteA, TensaoV
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.circuits import SuggestedCircuit
from eletrocopilot.engineering.currents.connection_voltage import (
    CircuitConnectionVoltageKind,
    CircuitConnectionVoltageResolution,
    resolver_tensao_ligacao_circuito,
)
from eletrocopilot.engineering.currents.residential import CircuitCurrentResult
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.references import CIRCUIT_APPARENT_CURRENT


def calcular_corrente_circuito_por_ligacao(
    circuito: SuggestedCircuit,
    *,
    ligacao: LigacaoCircuito,
    sistema: SistemaAlimentacao,
) -> CircuitCurrentResult:
    """Calculate current only for connection topologies represented unambiguously."""

    if not isinstance(circuito, SuggestedCircuit):
        raise EngineeringCalculationError(
            "circuito deve ser uma instancia de SuggestedCircuit."
        )

    if circuito.tensao_v is not None and not isinstance(circuito.tensao_v, TensaoV):
        raise EngineeringCalculationError(
            "tensao do circuito deve ser uma instancia de TensaoV."
        )

    voltage = resolver_tensao_ligacao_circuito(
        ligacao=ligacao,
        sistema=sistema,
    )

    topology = _resolve_supported_current_topology(
        ligacao,
        voltage,
    )

    _validate_declared_voltage_compatibility(
        circuito,
        voltage.tensao,
    )

    corrente = CorrenteA(circuito.potencia_total.valor / voltage.tensao.valor)
    ledger = CalculationLedger(
        contexto=f"Corrente por ligacao - {circuito.identificacao}"
    )
    step = _build_connection_current_step(
        circuito=circuito,
        ligacao=ligacao,
        sistema=sistema,
        voltage=voltage,
        topology=topology,
        corrente=corrente,
    )

    return CircuitCurrentResult(
        identificacao=circuito.identificacao,
        tipo=circuito.tipo,
        potencia_total=circuito.potencia_total,
        tensao=voltage.tensao,
        corrente=corrente,
        origem_tensao="ligacao_sistema_alimentacao",
        ledger=ledger.with_step(step),
    )


def _resolve_supported_current_topology(
    ligacao: LigacaoCircuito,
    voltage: CircuitConnectionVoltageResolution,
) -> str:
    phase_count = len(ligacao.fases_utilizadas)

    if voltage.tipo_tensao is CircuitConnectionVoltageKind.FASE_NEUTRO:
        if phase_count != 1:
            raise EngineeringCalculationError(
                "topologia fase-neutro inesperada para corrente."
            )
        return "1F+N"

    if voltage.tipo_tensao is CircuitConnectionVoltageKind.FASE_FASE:
        if phase_count == 2:
            return "2F"

        raise EngineeringCalculationError(
            "corrente de ligacao trifasica ainda nao pode ser calculada: "
            "o modelo atual nao declara uma carga trifasica balanceada nem "
            "uma formula de corrente trifasica aplicavel."
        )

    raise EngineeringCalculationError(
        "tipo de tensao da ligacao nao suportado para corrente."
    )


def _validate_declared_voltage_compatibility(
    circuito: SuggestedCircuit,
    resolved_voltage: TensaoV,
) -> None:
    conflicts: list[str] = []

    if (
        circuito.tensao_v is not None
        and circuito.tensao_v.valor != resolved_voltage.valor
    ):
        conflicts.append("circuito=" f"{circuito.tensao_v.valor} V")

    for carga in circuito.cargas:
        declared = carga.carga_declarada
        if declared is None or declared.tensao_v is None:
            continue

        if declared.tensao_v.valor != resolved_voltage.valor:
            conflicts.append(f"{carga.nome}={declared.tensao_v.valor} V")

    if conflicts:
        details = ", ".join(conflicts)
        raise EngineeringCalculationError(
            "tensao resolvida pela ligacao "
            f"({resolved_voltage.valor} V) diverge de tensao declarada: "
            f"{details}."
        )


def _build_connection_current_step(
    *,
    circuito: SuggestedCircuit,
    ligacao: LigacaoCircuito,
    sistema: SistemaAlimentacao,
    voltage: CircuitConnectionVoltageResolution,
    topology: str,
    corrente: CorrenteA,
) -> CalculationStep:
    phases = ", ".join(fase.value for fase in ligacao.fases_utilizadas)

    return CalculationStep(
        titulo=f"Corrente por ligacao do circuito {circuito.identificacao}",
        entradas=(
            LedgerValue(
                nome="identificacao do circuito",
                valor=circuito.identificacao,
            ),
            LedgerValue(
                nome="tipo do circuito",
                valor=circuito.tipo.value,
            ),
            LedgerValue.from_quantity(
                "potencia total do circuito",
                circuito.potencia_total,
            ),
            LedgerValue(
                nome="topologia de ligacao",
                valor=topology,
            ),
            LedgerValue(
                nome="fases utilizadas",
                valor=phases,
            ),
            LedgerValue(
                nome="neutro utilizado",
                valor="sim" if ligacao.neutro_utilizado else "nao",
            ),
            LedgerValue(
                nome="tipo de tensao",
                valor=voltage.tipo_tensao.value,
            ),
            LedgerValue.from_quantity(
                "tensao resolvida pela ligacao",
                voltage.tensao,
            ),
            LedgerValue(
                nome="origem dos dados de alimentacao",
                valor=sistema.origem_dados.value,
            ),
            LedgerValue(
                nome="substituicao",
                valor=(
                    f"I = {circuito.potencia_total.valor} VA / "
                    f"{voltage.tensao.valor} V"
                ),
            ),
        ),
        formula=Formula(
            expressao="I = S / U",
            variaveis=("I", "S", "U"),
            descricao=(
                "Corrente aparente para topologia explicitamente suportada "
                "pela ligacao declarada."
            ),
        ),
        regras_aplicadas=(
            applied_rule_from_reference(
                CIRCUIT_APPARENT_CURRENT,
                justificativa=(
                    "A tensao foi resolvida pela ligacao explicita e pelo "
                    "sistema de alimentacao. A formula I = S / U e aplicada "
                    "somente a 1F+N ou 2F sem neutro nesta fase."
                ),
            ),
        ),
        resultado=LedgerValue.from_quantity(
            "corrente aparente",
            corrente,
        ),
        justificativa_tecnica=(
            "A corrente foi calculada a partir da potencia aparente total "
            "e da tensao nominal determinada pela ligacao explicita. "
            "Esta etapa nao calcula corrente trifasica, nao balanceia "
            "fases e nao seleciona protecao ou condutor."
        ),
    )


__all__ = ["calcular_corrente_circuito_por_ligacao"]
