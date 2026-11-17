"""Explicit two-conductor voltage-drop estimate, independent of the UI.

This kernel does not validate a project's plan freshness or select cables.
Its caller must bind current, voltage and connection to the same current state.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from enum import StrEnum

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import MaterialCondutor
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import DecimalSafetyError, coerce_safe_decimal
from eletrocopilot.domain.validation import validate_required_text
from eletrocopilot.domain.value_objects import (
    BitolaCondutorMM2,
    ComprimentoM,
    CorrenteA,
    TensaoV,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    AppliedRule,
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)

MODEL_VERSION = "two-conductor-longitudinal-1.0"
FORMULA_SOURCE = (
    "https://www.electrical-installation.org/enwiki/"
    "Calculation_of_voltage_drop_in_steady_load_conditions"
)


class VoltageDropHypothesis(StrEnum):
    """Explicitly supported load and conductor arrangement."""

    TWO_EQUAL_CONDUCTORS_SINUSOIDAL_END_LOAD = (
        "dois_condutores_iguais_carga_senoidal_concentrada"
    )


class VoltageDropStatus(StrEnum):
    """Comparison concerns only the declared modeled segment."""

    SEM_COMPARACAO = "calculado_sem_comparacao"
    DENTRO_LIMITE_DECLARADO = "dentro_limite_declarado_do_trecho"
    ACIMA_LIMITE_DECLARADO = "acima_limite_declarado_do_trecho"
    FORA_APLICABILIDADE = "fora_da_aplicabilidade"


@dataclass(frozen=True, slots=True)
class VoltageDropCableParameters:
    """Declared cable parameters at the explicitly recorded operating conditions."""

    resistencia_ohm_km: Decimal
    reatancia_ohm_km: Decimal
    material: MaterialCondutor
    secao: BitolaCondutorMM2
    identificacao_cabo: str
    temperatura_condutor_c: Decimal
    frequencia_hz: Decimal
    disposicao: str
    fonte: str
    revisao_fonte: str
    justificativa_reatancia_zero: str | None = None

    def __post_init__(self) -> None:
        _decimal(self.resistencia_ohm_km, "resistencia_ohm_km", positive=True)
        _decimal(self.reatancia_ohm_km, "reatancia_ohm_km", nonnegative=True)
        _decimal(self.temperatura_condutor_c, "temperatura_condutor_c")
        if self.temperatura_condutor_c <= Decimal("-273.15"):
            raise EngineeringCalculationError("temperatura abaixo do limite fisico.")
        _decimal(self.frequencia_hz, "frequencia_hz", positive=True)
        if not isinstance(self.material, MaterialCondutor):
            raise EngineeringCalculationError("material deve ser MaterialCondutor.")
        if not isinstance(self.secao, BitolaCondutorMM2):
            raise EngineeringCalculationError("secao deve ser BitolaCondutorMM2.")
        _decimal(self.secao.valor, "secao", positive=True)
        for name in ("identificacao_cabo", "disposicao", "fonte", "revisao_fonte"):
            object.__setattr__(self, name, _text(getattr(self, name), name))
        if self.justificativa_reatancia_zero is not None:
            object.__setattr__(
                self,
                "justificativa_reatancia_zero",
                _text(
                    self.justificativa_reatancia_zero, "justificativa_reatancia_zero"
                ),
            )
        if self.reatancia_ohm_km == 0 and self.justificativa_reatancia_zero is None:
            raise EngineeringCalculationError("reatancia zero exige justificativa.")


@dataclass(frozen=True, slots=True)
class DeclaredVoltageDropLimit:
    """Optional project criterion, never an inferred normative limit."""

    percentual: Decimal
    referencia: str
    justificativa_trecho: str

    def __post_init__(self) -> None:
        _decimal(self.percentual, "limite percentual", positive=True)
        if self.percentual >= 100:
            raise EngineeringCalculationError(
                "limite percentual deve ser menor que 100."
            )
        for name in ("referencia", "justificativa_trecho"):
            object.__setattr__(self, name, _text(getattr(self, name), name))


@dataclass(frozen=True, slots=True)
class VoltageDropInput:
    """One isolated estimate; orchestration must supply current, coherent inputs."""

    identificacao_circuito: str
    ligacao: LigacaoCircuito
    comprimento: ComprimentoM
    corrente: CorrenteA
    tensao: TensaoV
    parametros: VoltageDropCableParameters
    cos_phi: Decimal
    hipotese: VoltageDropHypothesis
    justificativa_modelo: str
    limite: DeclaredVoltageDropLimit | None = None

    def __post_init__(self) -> None:
        for name in ("identificacao_circuito", "justificativa_modelo"):
            object.__setattr__(self, name, _text(getattr(self, name), name))
        if not isinstance(self.ligacao, LigacaoCircuito):
            raise EngineeringCalculationError("ligacao deve ser LigacaoCircuito.")
        phases = len(self.ligacao.fases_utilizadas)
        if not (
            (phases == 1 and self.ligacao.neutro_utilizado)
            or (phases == 2 and not self.ligacao.neutro_utilizado)
        ):
            raise EngineeringCalculationError("modelo suporta somente 1F+N e 2F.")
        for name, kind in (
            ("comprimento", ComprimentoM),
            ("corrente", CorrenteA),
            ("tensao", TensaoV),
        ):
            value = getattr(self, name)
            if not isinstance(value, kind):
                raise EngineeringCalculationError(f"{name} deve ser {kind.__name__}.")
            _decimal(
                value.valor,
                name,
                nonnegative=name == "corrente",
                positive=name != "corrente",
            )
        if not isinstance(self.parametros, VoltageDropCableParameters):
            raise EngineeringCalculationError("parametros de cabo invalidos.")
        _decimal(self.cos_phi, "cos_phi", positive=True)
        if self.cos_phi > 1:
            raise EngineeringCalculationError("cos_phi deve ser menor ou igual a um.")
        if not isinstance(self.hipotese, VoltageDropHypothesis):
            raise EngineeringCalculationError(
                "hipotese explicita suportada obrigatoria."
            )
        if self.limite is not None and not isinstance(
            self.limite, DeclaredVoltageDropLimit
        ):
            raise EngineeringCalculationError(
                "limite deve ser DeclaredVoltageDropLimit."
            )


@dataclass(frozen=True, slots=True)
class VoltageDropResult:
    """Raw immutable estimate; applicability takes precedence over comparison."""

    entrada: VoltageDropInput
    queda_v: Decimal
    queda_percentual: Decimal
    estado: VoltageDropStatus
    modelo: str
    ledger: CalculationLedger


def calcular_queda_tensao(entrada: VoltageDropInput) -> VoltageDropResult:
    """Estimate a steady-state segment with explicitly supplied R, X and cos phi."""
    if not isinstance(entrada, VoltageDropInput):
        raise EngineeringCalculationError("entrada deve ser VoltageDropInput.")
    # A fresh Context isolates precision, rounding, flags and traps from callers.
    with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
        length_km = entrada.comprimento.valor / Decimal("1000")
        sine = (Decimal("1") - entrada.cos_phi * entrada.cos_phi).sqrt()
        cable = entrada.parametros
        drop = (
            Decimal("2")
            * entrada.corrente.valor
            * length_km
            * (
                cable.resistencia_ohm_km * entrada.cos_phi
                + cable.reatancia_ohm_km * sine
            )
        )
        percentage = Decimal("100") * drop / entrada.tensao.valor
        if drop >= entrada.tensao.valor:
            status = VoltageDropStatus.FORA_APLICABILIDADE
        elif entrada.limite is None:
            status = VoltageDropStatus.SEM_COMPARACAO
        elif percentage <= entrada.limite.percentual:
            status = VoltageDropStatus.DENTRO_LIMITE_DECLARADO
        else:
            status = VoltageDropStatus.ACIMA_LIMITE_DECLARADO
    return VoltageDropResult(
        entrada=entrada,
        queda_v=drop,
        queda_percentual=percentage,
        estado=status,
        modelo=MODEL_VERSION,
        ledger=_ledger(entrada, length_km, sine, drop, percentage, status),
    )


def _decimal(
    value: Decimal, name: str, *, positive: bool = False, nonnegative: bool = False
) -> None:
    if not isinstance(value, Decimal):
        raise EngineeringCalculationError(f"{name} deve ser Decimal.")
    try:
        coerce_safe_decimal(value)
    except DecimalSafetyError as exc:
        raise EngineeringCalculationError(f"{name} invalido: {exc}") from exc
    if positive and value <= 0:
        raise EngineeringCalculationError(f"{name} deve ser positivo.")
    if nonnegative and value < 0:
        raise EngineeringCalculationError(f"{name} nao pode ser negativo.")


def _text(value: str, name: str) -> str:
    try:
        return validate_required_text(value, name)
    except DomainValidationError as exc:
        raise EngineeringCalculationError(str(exc)) from exc


def _ledger(
    entrada: VoltageDropInput,
    length_km: Decimal,
    sine: Decimal,
    drop: Decimal,
    percentage: Decimal,
    status: VoltageDropStatus,
) -> CalculationLedger:
    p = entrada.parametros
    inputs: tuple[LedgerValue, ...] = (
        LedgerValue("circuito", entrada.identificacao_circuito),
        LedgerValue("modelo", MODEL_VERSION),
        LedgerValue("hipotese", entrada.hipotese.value),
        LedgerValue("justificativa do modelo", entrada.justificativa_modelo),
        LedgerValue(
            "fases", ",".join(f.value for f in entrada.ligacao.fases_utilizadas)
        ),
        LedgerValue("neutro", "sim" if entrada.ligacao.neutro_utilizado else "nao"),
        LedgerValue.from_quantity("comprimento de ida", entrada.comprimento),
        LedgerValue.from_quantity("corrente", entrada.corrente),
        LedgerValue.from_quantity("tensao nominal", entrada.tensao),
        LedgerValue("R", p.resistencia_ohm_km, "ohm/km"),
        LedgerValue("X", p.reatancia_ohm_km, "ohm/km"),
        LedgerValue("cos_phi", entrada.cos_phi),
        LedgerValue("cabo", p.identificacao_cabo),
        LedgerValue("material", p.material.value),
        LedgerValue.from_quantity("secao declarada", p.secao),
        LedgerValue("temperatura do condutor", p.temperatura_condutor_c, "C"),
        LedgerValue("frequencia", p.frequencia_hz, "Hz"),
        LedgerValue("disposicao", p.disposicao),
        LedgerValue("fonte dos parametros", p.fonte),
        LedgerValue("revisao da fonte", p.revisao_fonte),
    )
    if p.justificativa_reatancia_zero is not None:
        inputs += (
            LedgerValue("justificativa de X zero", p.justificativa_reatancia_zero),
        )
    criterion = entrada.limite
    if criterion is not None:
        inputs += (
            LedgerValue("limite declarado do trecho", criterion.percentual, "%"),
            LedgerValue("referencia do limite", criterion.referencia),
            LedgerValue("justificativa do trecho", criterion.justificativa_trecho),
        )
    rule = AppliedRule(
        codigo=MODEL_VERSION,
        fonte=FORMULA_SOURCE,
        versao="G29",
        titulo="Aproximacao longitudinal para dois condutores",
        justificativa="Hipotese declarada, sem certificacao normativa.",
    )
    # Standard ledger execution IDs/timestamps are intentionally not content hashes.
    steps = (
        CalculationStep(
            titulo="Conversao do percurso de ida",
            entradas=inputs,
            justificativa_tecnica="Metros para quilometros, sem duplicar o percurso.",
            formula=Formula("L_km = L_m / 1000"),
            resultado=LedgerValue("L_km", length_km, "km"),
        ),
        CalculationStep(
            titulo="Componente senoidal atrasada",
            entradas=(LedgerValue("cos_phi", entrada.cos_phi),),
            justificativa_tecnica="Regime senoidal declarado, seno nao negativo.",
            formula=Formula("sin_phi = sqrt(1 - cos_phi * cos_phi)"),
            resultado=LedgerValue("sin_phi", sine),
        ),
        CalculationStep(
            titulo="Queda no trecho",
            entradas=(
                LedgerValue("I", entrada.corrente.valor, "A"),
                LedgerValue("L_km", length_km, "km"),
                LedgerValue("R", p.resistencia_ohm_km, "ohm/km"),
                LedgerValue("X", p.reatancia_ohm_km, "ohm/km"),
                LedgerValue("cos_phi", entrada.cos_phi),
                LedgerValue("sin_phi", sine),
            ),
            justificativa_tecnica=(
                "Ida e retorno de parametros iguais, sem queda a montante."
            ),
            formula=Formula("delta_U = 2 * I * L_km * (R * cos_phi + X * sin_phi)"),
            regras_aplicadas=(rule,),
            resultado=LedgerValue("queda", drop, "V"),
            observacoes=(
                "Carga concentrada. Nao seleciona cabo nem verifica "
                "a instalacao completa."
            ),
        ),
        CalculationStep(
            titulo="Percentual e criterio do trecho",
            entradas=(
                LedgerValue("queda", drop, "V"),
                LedgerValue("U", entrada.tensao.valor, "V"),
            )
            + (
                ()
                if criterion is None
                else (LedgerValue("limite declarado", criterion.percentual, "%"),)
            ),
            justificativa_tecnica="Comparacao interna sem arredondamento visual.",
            formula=Formula("percentual = 100 * delta_U / U"),
            resultado=LedgerValue("queda percentual", percentage, "%"),
            observacoes=status.value,
        ),
    )
    return CalculationLedger(
        contexto=f"Queda de tensao - {entrada.identificacao_circuito}", passos=steps
    )
