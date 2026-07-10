"""Initial calculation memorial structure.

The memorial organizes already-produced deterministic results. It does not
execute electrical calculations and does not render PDF.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.validation import validate_required_text
from eletrocopilot.engineering.circuits import CircuitDivisionResult
from eletrocopilot.engineering.conductors import ConductorSizingPreparationResult
from eletrocopilot.engineering.currents import CircuitCurrentCalculationResult
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import ProjectLoadForecastResult
from eletrocopilot.engineering.memorial.calculation_ledger import CalculationLedger
from eletrocopilot.standards.nbr5410.assumptions import ASSUMPTIONS, MVP_LIMITATIONS
from eletrocopilot.standards.nbr5410.references import (
    INTERNAL_REFERENCES,
    StandardReference,
)
from eletrocopilot.standards.nbr5410.version import (
    STANDARD_CORRECTED_VERSION_YEAR,
    STANDARD_EDITION,
    STANDARD_EDITION_YEAR,
    STANDARD_NAME,
    STANDARD_REFERENCE_USE,
    STANDARD_SCOPE_LIMITATION,
)

COPILOT_NOTICE = (
    "O EletroCopilot e um copiloto tecnico para organizacao e rastreabilidade "
    "de calculos deterministicos. Ele nao substitui validacao profissional."
)
PROTECTED_DATA_NOTICE = (
    "Dados normativos protegidos nao sao copiados no codigo; condutores "
    "permanecem bloqueados sem parametrizacao oficial/licenciada."
)


class ConductorSizingMemorialStatusType(StrEnum):
    """Conductor sizing status represented in the initial memorial."""

    BLOQUEADO = "bloqueado"
    PREPARADO = "preparado"
    DIMENSIONADO_PRELIMINAR = "dimensionado_preliminar"


@dataclass(frozen=True, slots=True)
class NormativeBaseSummary:
    """Normative source metadata used by the memorial."""

    norma: str
    edicao: int
    versao_corrigida: int
    identificacao: str
    uso: str
    limitacao: str


@dataclass(frozen=True, slots=True)
class MemorialEnvironmentSummary:
    """Environment summary shown in the initial memorial."""

    ambiente: Ambiente


@dataclass(frozen=True, slots=True)
class MemorialLoadSummary:
    """Declared load summary shown in the initial memorial."""

    ambiente: Ambiente
    carga: Carga


@dataclass(frozen=True, slots=True)
class ConductorSizingMemorialStatus:
    """Conductor sizing status and blocking reason for one circuit."""

    identificacao_circuito: str
    status: ConductorSizingMemorialStatusType
    mensagem: str
    motivo: str
    ledger: CalculationLedger | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "identificacao_circuito",
            validate_required_text(
                self.identificacao_circuito,
                "identificacao do circuito",
            ),
        )
        if not isinstance(self.status, ConductorSizingMemorialStatusType):
            msg = "status deve ser ConductorSizingMemorialStatusType."
            raise EngineeringCalculationError(msg)
        object.__setattr__(
            self,
            "mensagem",
            validate_required_text(self.mensagem, "mensagem"),
        )
        object.__setattr__(
            self,
            "motivo",
            validate_required_text(self.motivo, "motivo"),
        )
        if self.ledger is not None and not isinstance(self.ledger, CalculationLedger):
            msg = "ledger deve ser CalculationLedger."
            raise EngineeringCalculationError(msg)


@dataclass(frozen=True, slots=True)
class InitialCalculationMemorial:
    """Structured initial calculation memorial."""

    projeto: Projeto
    aviso_copiloto: str
    norma_base: NormativeBaseSummary
    aviso_dados_protegidos: str
    ambientes: tuple[MemorialEnvironmentSummary, ...]
    cargas: tuple[MemorialLoadSummary, ...]
    previsao_carga: ProjectLoadForecastResult
    divisao_circuitos: CircuitDivisionResult
    correntes_circuitos: CircuitCurrentCalculationResult
    preparacoes_condutores: tuple[ConductorSizingPreparationResult, ...]
    status_dimensionamento_condutores: tuple[ConductorSizingMemorialStatus, ...]
    referencias_internas: tuple[StandardReference, ...]
    hipoteses: tuple[str, ...]
    limitacoes_mvp: tuple[str, ...]
    ledgers: tuple[CalculationLedger, ...]


def registrar_bloqueio_dimensionamento_condutor(
    preparacao: ConductorSizingPreparationResult,
    erro: EngineeringCalculationError,
    *,
    motivo: str = "ausencia_dados_oficiais_licenciados",
) -> ConductorSizingMemorialStatus:
    """Create a conductor sizing blocked status from an engineering error."""

    if not isinstance(preparacao, ConductorSizingPreparationResult):
        msg = "preparacao deve ser ConductorSizingPreparationResult."
        raise EngineeringCalculationError(msg)
    if not isinstance(erro, EngineeringCalculationError):
        msg = "erro deve ser EngineeringCalculationError."
        raise EngineeringCalculationError(msg)

    return ConductorSizingMemorialStatus(
        identificacao_circuito=preparacao.corrente_circuito.identificacao,
        status=ConductorSizingMemorialStatusType.BLOQUEADO,
        mensagem=str(erro),
        motivo=motivo,
        ledger=preparacao.ledger,
    )


def gerar_memorial_calculo_inicial(
    *,
    projeto: Projeto,
    previsao_carga: ProjectLoadForecastResult,
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
    preparacoes_condutores: Sequence[ConductorSizingPreparationResult],
    status_dimensionamento_condutores: Sequence[ConductorSizingMemorialStatus],
) -> InitialCalculationMemorial:
    """Create an initial memorial from already-calculated deterministic results."""

    _validate_inputs(
        projeto,
        previsao_carga,
        divisao_circuitos,
        correntes_circuitos,
        preparacoes_condutores,
        status_dimensionamento_condutores,
    )

    return InitialCalculationMemorial(
        projeto=projeto,
        aviso_copiloto=COPILOT_NOTICE,
        norma_base=_build_normative_summary(),
        aviso_dados_protegidos=PROTECTED_DATA_NOTICE,
        ambientes=tuple(
            MemorialEnvironmentSummary(ambiente=ambiente)
            for ambiente in projeto.ambientes
        ),
        cargas=_collect_load_summaries(projeto),
        previsao_carga=previsao_carga,
        divisao_circuitos=divisao_circuitos,
        correntes_circuitos=correntes_circuitos,
        preparacoes_condutores=tuple(preparacoes_condutores),
        status_dimensionamento_condutores=tuple(status_dimensionamento_condutores),
        referencias_internas=INTERNAL_REFERENCES,
        hipoteses=ASSUMPTIONS,
        limitacoes_mvp=MVP_LIMITATIONS,
        ledgers=_collect_ledgers(
            previsao_carga,
            divisao_circuitos,
            correntes_circuitos,
            tuple(preparacoes_condutores),
            tuple(status_dimensionamento_condutores),
        ),
    )


def _build_normative_summary() -> NormativeBaseSummary:
    return NormativeBaseSummary(
        norma=STANDARD_NAME,
        edicao=STANDARD_EDITION_YEAR,
        versao_corrigida=STANDARD_CORRECTED_VERSION_YEAR,
        identificacao=STANDARD_EDITION,
        uso=STANDARD_REFERENCE_USE,
        limitacao=STANDARD_SCOPE_LIMITATION,
    )


def _collect_load_summaries(projeto: Projeto) -> tuple[MemorialLoadSummary, ...]:
    return tuple(
        MemorialLoadSummary(ambiente=ambiente, carga=carga)
        for ambiente in projeto.ambientes
        for carga in ambiente.cargas
    )


def _validate_inputs(
    projeto: Projeto,
    previsao_carga: ProjectLoadForecastResult,
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
    preparacoes_condutores: Sequence[ConductorSizingPreparationResult],
    status_dimensionamento_condutores: Sequence[ConductorSizingMemorialStatus],
) -> None:
    if not isinstance(projeto, Projeto):
        msg = "projeto deve ser Projeto."
        raise EngineeringCalculationError(msg)
    if not isinstance(previsao_carga, ProjectLoadForecastResult):
        msg = "previsao_carga deve ser ProjectLoadForecastResult."
        raise EngineeringCalculationError(msg)
    if not isinstance(divisao_circuitos, CircuitDivisionResult):
        msg = "divisao_circuitos deve ser CircuitDivisionResult."
        raise EngineeringCalculationError(msg)
    if not isinstance(correntes_circuitos, CircuitCurrentCalculationResult):
        msg = "correntes_circuitos deve ser CircuitCurrentCalculationResult."
        raise EngineeringCalculationError(msg)

    _validate_project_consistency(projeto, previsao_carga, divisao_circuitos)
    preparations = _validate_sequence(
        preparacoes_condutores,
        ConductorSizingPreparationResult,
        "preparacoes_condutores",
    )
    statuses = _validate_sequence(
        status_dimensionamento_condutores,
        ConductorSizingMemorialStatus,
        "status_dimensionamento_condutores",
    )
    _validate_circuit_consistency(divisao_circuitos, correntes_circuitos)
    _validate_conductor_consistency(correntes_circuitos, preparations, statuses)


def _validate_project_consistency(
    projeto: Projeto,
    previsao_carga: ProjectLoadForecastResult,
    divisao_circuitos: CircuitDivisionResult,
) -> None:
    if previsao_carga.projeto.id != projeto.id:
        msg = "previsao_carga pertence a outro projeto."
        raise EngineeringCalculationError(msg)
    if divisao_circuitos.projeto.id != projeto.id:
        msg = "divisao_circuitos pertence a outro projeto."
        raise EngineeringCalculationError(msg)


def _validate_circuit_consistency(
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
) -> None:
    circuit_ids = {circuito.identificacao for circuito in divisao_circuitos.circuitos}
    current_ids = {corrente.identificacao for corrente in correntes_circuitos.circuitos}
    if current_ids != circuit_ids:
        msg = "correntes_circuitos nao corresponde aos circuitos divididos."
        raise EngineeringCalculationError(msg)


def _validate_conductor_consistency(
    correntes_circuitos: CircuitCurrentCalculationResult,
    preparacoes: tuple[ConductorSizingPreparationResult, ...],
    statuses: tuple[ConductorSizingMemorialStatus, ...],
) -> None:
    current_ids = {corrente.identificacao for corrente in correntes_circuitos.circuitos}
    preparation_ids = {
        preparacao.corrente_circuito.identificacao for preparacao in preparacoes
    }
    status_ids = {status.identificacao_circuito for status in statuses}

    if preparation_ids != current_ids:
        msg = "preparacoes_condutores nao cobre todos os circuitos com corrente."
        raise EngineeringCalculationError(msg)
    if status_ids != preparation_ids:
        msg = "status_dimensionamento_condutores nao cobre todas as preparacoes."
        raise EngineeringCalculationError(msg)


def _validate_sequence[T](
    values: Sequence[object],
    expected_type: type[T],
    field_name: str,
) -> tuple[T, ...]:
    if isinstance(values, (str, bytes)):
        msg = f"{field_name} deve ser uma sequencia."
        raise EngineeringCalculationError(msg)

    result: list[T] = []
    for value in values:
        if not isinstance(value, expected_type):
            msg = f"{field_name} contem item invalido."
            raise EngineeringCalculationError(msg)
        result.append(value)
    return tuple(result)


def _collect_ledgers(
    previsao_carga: ProjectLoadForecastResult,
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
    preparacoes: tuple[ConductorSizingPreparationResult, ...],
    statuses: tuple[ConductorSizingMemorialStatus, ...],
) -> tuple[CalculationLedger, ...]:
    ledgers: list[CalculationLedger] = [previsao_carga.ledger]
    ledgers.extend(result.ledger for result in previsao_carga.ambientes)
    ledgers.append(divisao_circuitos.ledger)
    ledgers.extend(circuito.ledger for circuito in divisao_circuitos.circuitos)
    ledgers.append(correntes_circuitos.ledger)
    ledgers.extend(corrente.ledger for corrente in correntes_circuitos.circuitos)
    ledgers.extend(preparacao.ledger for preparacao in preparacoes)
    ledgers.extend(status.ledger for status in statuses if status.ledger is not None)
    return tuple(ledgers)
