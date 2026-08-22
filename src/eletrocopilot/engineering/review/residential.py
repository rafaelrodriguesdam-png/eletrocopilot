"""Deterministic residential normative review orchestration.

This module consumes engineering outputs that were already calculated. It does
not recalculate electrical rules and does not depend on presentation or
infrastructure layers.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.domain.enums import TipoCarga, TipoCircuito
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
)
from eletrocopilot.engineering.provenance import (
    CalculationFingerprint,
    RulesetManifest,
    RulesetStatus,
    canonical_sha256,
)
from eletrocopilot.engineering.provenance.residential import (
    build_residential_project_technical_inputs,
)
from eletrocopilot.engineering.reports import InitialReportPackage
from eletrocopilot.engineering.review.models import (
    BlockingDependency,
    BlockingDependencyKind,
    FindingReviewStatus,
    NormativeAssumption,
    NormativeEvidence,
    NormativeEvidenceKind,
    NormativeFinding,
    NormativeFindingSeverity,
    NormativeFindingStatus,
    NormativeFindingTarget,
    NormativeFindingTargetType,
    NormativeSourceReference,
    NormativeSourceStatus,
)
from eletrocopilot.standards.nbr5410.residential import TUG_QUANTITY_POLICY

REVIEW_SCHEMA_VERSION = "1.0"
PRIMARY_NORMATIVE_SOURCE_ID = "SRC-NBR5410-MVP"


class ResidentialReviewValidationError(ValueError):
    """Raised when review inputs are structurally inconsistent."""


@dataclass(frozen=True, slots=True)
class ResidentialReviewContext:
    """Already-calculated inputs required by the central review use case."""

    pacote: InitialReportPackage
    fingerprint: CalculationFingerprint
    ruleset: RulesetManifest
    fontes: tuple[NormativeSourceReference, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.pacote, InitialReportPackage):
            raise ResidentialReviewValidationError(
                "pacote deve ser InitialReportPackage."
            )
        if not isinstance(self.fingerprint, CalculationFingerprint):
            raise ResidentialReviewValidationError(
                "fingerprint deve ser CalculationFingerprint."
            )
        if not isinstance(self.ruleset, RulesetManifest):
            raise ResidentialReviewValidationError("ruleset deve ser RulesetManifest.")
        object.__setattr__(self, "fontes", _sorted_sources(self.fontes))


@dataclass(frozen=True, slots=True)
class ResidentialProjectReview:
    """Stable review result without UI, timestamps or mutable entities."""

    review_schema_version: str
    identificacao_tecnica_projeto: str
    nome_projeto: str
    ruleset: RulesetManifest
    fingerprint: CalculationFingerprint
    fontes: tuple[NormativeSourceReference, ...]
    achados: tuple[NormativeFinding, ...]

    def __post_init__(self) -> None:
        _validate_text(
            self.review_schema_version,
            "review_schema_version",
            max_length=40,
        )
        _validate_text(
            self.identificacao_tecnica_projeto,
            "identificacao tecnica do projeto",
            max_length=160,
        )
        _validate_text(self.nome_projeto, "nome do projeto", max_length=200)
        if not isinstance(self.ruleset, RulesetManifest):
            raise ResidentialReviewValidationError("ruleset deve ser RulesetManifest.")
        if not isinstance(self.fingerprint, CalculationFingerprint):
            raise ResidentialReviewValidationError(
                "fingerprint deve ser CalculationFingerprint."
            )
        object.__setattr__(self, "fontes", _sorted_sources(self.fontes))
        object.__setattr__(self, "achados", _sorted_findings(self.achados))


def construir_revisao_projeto_residencial(
    contexto: ResidentialReviewContext,
) -> ResidentialProjectReview:
    """Build deterministic findings from already-calculated project outputs."""

    if not isinstance(contexto, ResidentialReviewContext):
        raise ResidentialReviewValidationError(
            "contexto deve ser ResidentialReviewContext."
        )

    _validate_context_consistency(contexto)
    source = _primary_source(contexto.fontes)
    pacote = contexto.pacote

    findings = [
        _build_tug_segregation_finding(pacote, source),
        _build_circuit_grouping_finding(pacote, source),
        _build_voltage_provenance_finding(pacote, source),
        *_build_conductor_findings(pacote, source),
        _build_ruleset_finding(contexto.ruleset, source),
    ]

    return ResidentialProjectReview(
        review_schema_version=REVIEW_SCHEMA_VERSION,
        identificacao_tecnica_projeto=(
            f"PROJECT-SHA256-{contexto.fingerprint.fingerprint_digest.upper()}"
        ),
        nome_projeto=pacote.projeto.nome,
        ruleset=contexto.ruleset,
        fingerprint=contexto.fingerprint,
        fontes=contexto.fontes,
        achados=tuple(findings),
    )


def _validate_context_consistency(contexto: ResidentialReviewContext) -> None:
    pacote = contexto.pacote
    memorial = pacote.memorial_calculo

    project_ids = {
        pacote.projeto.id,
        memorial.projeto.id,
        pacote.lista_materiais.projeto.id,
        memorial.previsao_carga.projeto.id,
        memorial.divisao_circuitos.projeto.id,
    }
    if len(project_ids) != 1:
        raise ResidentialReviewValidationError(
            "pacote, memorial, previsao, divisao e materiais devem pertencer "
            "ao mesmo projeto."
        )

    circuit_ids = {
        circuito.identificacao for circuito in memorial.divisao_circuitos.circuitos
    }
    current_ids = {
        corrente.identificacao for corrente in memorial.correntes_circuitos.circuitos
    }
    preparation_ids = {
        preparacao.corrente_circuito.identificacao
        for preparacao in memorial.preparacoes_condutores
    }
    status_ids = {
        status.identificacao_circuito
        for status in memorial.status_dimensionamento_condutores
    }
    report_block_ids = {status.identificacao for status in pacote.status_bloqueios}
    material_block_ids = {
        status.identificacao_circuito
        for status in pacote.lista_materiais.observacoes_condutores
    }

    collections = (
        current_ids,
        preparation_ids,
        status_ids,
        report_block_ids,
        material_block_ids,
    )
    if not circuit_ids or any(item != circuit_ids for item in collections):
        raise ResidentialReviewValidationError(
            "circuitos, correntes, preparacoes e bloqueios devem possuir "
            "as mesmas identificacoes."
        )

    if contexto.fingerprint.ruleset != contexto.ruleset:
        raise ResidentialReviewValidationError(
            "fingerprint e contexto de revisao usam rulesets diferentes."
        )
    if pacote.versao_politica_interna != contexto.ruleset.ruleset_version:
        raise ResidentialReviewValidationError(
            "versao da politica do pacote diverge do RulesetManifest."
        )

    expected_inputs = build_residential_project_technical_inputs(pacote.projeto)
    expected_inputs_digest = canonical_sha256(expected_inputs)
    fingerprint_inputs_digest = canonical_sha256(contexto.fingerprint.technical_inputs)
    if fingerprint_inputs_digest != expected_inputs_digest:
        raise ResidentialReviewValidationError(
            "fingerprint nao corresponde aos dados tecnicos do projeto."
        )


def _build_tug_segregation_finding(
    pacote: InitialReportPackage,
    source: NormativeSourceReference,
) -> NormativeFinding:
    memorial = pacote.memorial_calculo
    cooking_service_types = TUG_QUANTITY_POLICY.cooking_service_types
    has_general_environment = any(
        item.ambiente.tipo not in cooking_service_types
        for item in memorial.previsao_carga.ambientes
    )
    has_cooking_service_environment = any(
        item.ambiente.tipo in cooking_service_types
        for item in memorial.previsao_carga.ambientes
    )

    tug_circuits = tuple(
        circuito
        for circuito in memorial.divisao_circuitos.circuitos
        if circuito.tipo == TipoCircuito.TOMADAS_USO_GERAL
    )

    mixed_circuit = False
    has_general_circuit = False
    has_cooking_service_circuit = False
    for circuito in tug_circuits:
        contains_cooking_service = any(
            ambiente.tipo in cooking_service_types for ambiente in circuito.ambientes
        )
        contains_general = any(
            ambiente.tipo not in cooking_service_types
            for ambiente in circuito.ambientes
        )
        mixed_circuit = mixed_circuit or (contains_cooking_service and contains_general)
        has_general_circuit = has_general_circuit or (
            contains_general and not contains_cooking_service
        )
        has_cooking_service_circuit = has_cooking_service_circuit or (
            contains_cooking_service and not contains_general
        )

    expected_power = _expected_tug_power(pacote)
    actual_power = _sum_tug_circuit_power(pacote)
    power_preserved = expected_power == actual_power

    if not (has_general_environment and has_cooking_service_environment):
        status = NormativeFindingStatus.NAO_APLICAVEL
        description = (
            "O projeto possui somente um dos grupos funcionais de TUG; "
            "a verificacao de segregacao entre os dois grupos nao se aplica."
        )
    elif (
        not mixed_circuit
        and has_general_circuit
        and has_cooking_service_circuit
        and power_preserved
    ):
        status = NormativeFindingStatus.ATENDIDO
        description = (
            "Os circuitos preliminares de TUG separam ambientes gerais do "
            "grupo cozinha/servico e preservam a potencia TUG considerada."
        )
    else:
        status = NormativeFindingStatus.NAO_ATENDIDO
        description = (
            "A divisao preliminar de TUG apresentou mistura de grupos, "
            "ausencia de um grupo esperado ou divergencia na potencia TUG."
        )

    return NormativeFinding(
        identificacao="FND-CAP-TUG-SEGREGATION",
        capacidade_id="CAP-TUG-SEGREGATION",
        titulo="Segregacao preliminar das TUG",
        descricao=description,
        status=status,
        severidade=NormativeFindingSeverity.ALTA,
        estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
        alvo=_project_target(pacote),
        fontes=(source,),
        evidencias=(
            NormativeEvidence(
                identificacao="EVD-TUG-SEGREGATION-ENGINE",
                tipo=NormativeEvidenceKind.RESULTADO_MOTOR,
                descricao=(
                    "Circuitos e ambientes associados produzidos pelo motor "
                    "deterministico."
                ),
                referencia="engine:circuit-division:tug-groups",
            ),
            NormativeEvidence(
                identificacao="EVD-TUG-SEGREGATION-LEDGER",
                tipo=NormativeEvidenceKind.LEDGER,
                descricao=("Registro semantico da divisao logica dos circuitos."),
                referencia="ledger:circuit-division",
            ),
        ),
        hipoteses=(
            NormativeAssumption(
                identificacao="ASM-TUG-SEGREGATION-PRELIMINARY",
                descricao=(
                    "A verificacao cobre somente a segregacao funcional "
                    "preliminar implementada no MVP."
                ),
            ),
        ),
    )


def _build_circuit_grouping_finding(
    pacote: InitialReportPackage,
    source: NormativeSourceReference,
) -> NormativeFinding:
    return NormativeFinding(
        identificacao="FND-CAP-CIRCUIT-GROUPING",
        capacidade_id="CAP-CIRCUIT-GROUPING",
        titulo="Divisao final dos circuitos",
        descricao=(
            "A organizacao atual continua logica e preliminar. O sistema de "
            "alimentacao e as ligacoes explicitas ja podem ser representados, "
            "mas a divisao executiva final ainda depende de protecoes, queda "
            "de tensao, balanceamento, condutores finais e revisao tecnica."
        ),
        status=NormativeFindingStatus.PENDENTE,
        severidade=NormativeFindingSeverity.ALTA,
        estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
        alvo=_project_target(pacote),
        fontes=(source,),
        evidencias=(
            NormativeEvidence(
                identificacao="EVD-CIRCUIT-GROUPING-LEDGER",
                tipo=NormativeEvidenceKind.LEDGER,
                descricao=("Resumo deterministico da divisao logica de circuitos."),
                referencia="ledger:circuit-division",
            ),
            NormativeEvidence(
                identificacao="EVD-REPORT-INITIAL-PACKAGE",
                tipo=NormativeEvidenceKind.RELATORIO,
                descricao=(
                    "Pacote consolidado produzido a partir do mesmo memorial "
                    "e da mesma lista de materiais."
                ),
                referencia="report:initial-package",
            ),
        ),
        hipoteses=(
            NormativeAssumption(
                identificacao="ASM-CIRCUIT-GROUPING-PRELIMINARY",
                descricao=(
                    "Os circuitos atuais nao representam divisao executiva "
                    "definitiva."
                ),
            ),
        ),
    )


def _build_voltage_provenance_finding(
    pacote: InitialReportPackage,
    source: NormativeSourceReference,
) -> NormativeFinding:
    currents = pacote.memorial_calculo.correntes_circuitos.circuitos
    allowed_origins = {"circuito", "cargas_associadas", "projeto"}
    origins_are_traceable = bool(currents) and all(
        current.origem_tensao in allowed_origins for current in currents
    )

    return NormativeFinding(
        identificacao="FND-CAP-VOLTAGE-PROVENANCE",
        capacidade_id="CAP-VOLTAGE-PROVENANCE",
        titulo="Proveniencia da tensao dos circuitos",
        descricao=(
            "Todos os circuitos registram uma origem de tensao reconhecida."
            if origins_are_traceable
            else "Existe circuito sem origem de tensao reconhecida."
        ),
        status=(
            NormativeFindingStatus.ATENDIDO
            if origins_are_traceable
            else NormativeFindingStatus.NAO_ATENDIDO
        ),
        severidade=NormativeFindingSeverity.ALTA,
        estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
        alvo=_project_target(pacote),
        fontes=(source,),
        evidencias=(
            NormativeEvidence(
                identificacao="EVD-VOLTAGE-PROVENANCE-ENGINE",
                tipo=NormativeEvidenceKind.RESULTADO_MOTOR,
                descricao=("Origem da tensao registrada em cada corrente de circuito."),
                referencia="engine:apparent-current:voltage-origin",
            ),
        ),
        hipoteses=(
            NormativeAssumption(
                identificacao="ASM-VOLTAGE-PROVENANCE-NOT-SUPPLY",
                descricao=(
                    "Esta verificacao cobre a corrente de referencia do "
                    "fluxo-base e nao substitui a rastreabilidade da corrente "
                    "conforme ligacao pos-24C."
                ),
            ),
        ),
    )


def _build_conductor_findings(
    pacote: InitialReportPackage,
    source: NormativeSourceReference,
) -> tuple[NormativeFinding, ...]:
    findings: list[NormativeFinding] = []

    for item in pacote.memorial_calculo.status_dimensionamento_condutores:
        circuit_id = item.identificacao_circuito
        if item.status == ConductorSizingMemorialStatusType.BLOQUEADO:
            status = NormativeFindingStatus.BLOQUEADO
            dependencies: tuple[BlockingDependency, ...] = (
                BlockingDependency(
                    identificacao="DEP-CONDUCTOR-OFFICIAL-PARAMETRIZATION",
                    tipo=BlockingDependencyKind.PARAMETRIZACAO,
                    descricao=(
                        "Dados oficiais ou licenciados de capacidade de "
                        "conducao ainda nao estao parametrizados."
                    ),
                ),
            )
            description = (
                "A selecao do condutor permanece bloqueada pela politica "
                "padrao do MVP."
            )
        else:
            status = NormativeFindingStatus.PENDENTE
            dependencies = ()
            description = (
                "O circuito possui preparacao ou selecao preliminar, mas "
                "ainda nao representa dimensionamento final."
            )

        findings.append(
            NormativeFinding(
                identificacao=f"FND-CAP-CONDUCTOR-SIZING-{circuit_id}",
                capacidade_id="CAP-CONDUCTOR-SIZING",
                titulo=f"Dimensionamento do condutor {circuit_id}",
                descricao=description,
                status=status,
                severidade=NormativeFindingSeverity.BLOQUEADORA,
                estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
                alvo=NormativeFindingTarget(
                    tipo=NormativeFindingTargetType.CIRCUITO,
                    identificacao=circuit_id,
                    rotulo=f"Circuito preliminar {circuit_id}",
                ),
                fontes=(source,),
                evidencias=(
                    NormativeEvidence(
                        identificacao=f"EVD-CONDUCTOR-STATUS-{circuit_id}",
                        tipo=NormativeEvidenceKind.BLOQUEIO,
                        descricao=(
                            "Estado estruturado de dimensionamento do condutor."
                        ),
                        referencia=f"block:conductor:{circuit_id}",
                    ),
                ),
                hipoteses=(
                    NormativeAssumption(
                        identificacao="ASM-CONDUCTOR-NOT-FINAL",
                        descricao=(
                            "Nenhum estado desta fase representa selecao "
                            "executiva final de condutor."
                        ),
                    ),
                ),
                dependencias_bloqueantes=dependencies,
            )
        )

    return tuple(findings)


def _build_ruleset_finding(
    ruleset: RulesetManifest,
    source: NormativeSourceReference,
) -> NormativeFinding:
    if ruleset.status == RulesetStatus.APPROVED_FOR_USE:
        status = NormativeFindingStatus.ATENDIDO
        description = "O ruleset esta marcado como aprovado para uso."
    elif ruleset.status == RulesetStatus.RETIRED:
        status = NormativeFindingStatus.NAO_ATENDIDO
        description = "O ruleset usado na revisao esta retirado."
    else:
        status = NormativeFindingStatus.PENDENTE
        description = "O ruleset ainda exige evolucao de governanca e revisao humana."

    return NormativeFinding(
        identificacao="FND-RULESET-REVIEW-STATE",
        capacidade_id="CAP-RULESET-REVIEW",
        titulo="Estado de revisao do ruleset",
        descricao=description,
        status=status,
        severidade=NormativeFindingSeverity.INFORMATIVA,
        estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
        alvo=NormativeFindingTarget(
            tipo=NormativeFindingTargetType.RULESET,
            identificacao=ruleset.ruleset_id,
            rotulo=ruleset.ruleset_version,
        ),
        fontes=(source,),
        evidencias=(
            NormativeEvidence(
                identificacao="EVD-RULESET-MANIFEST",
                tipo=NormativeEvidenceKind.RULESET,
                descricao=("Identidade, versao, estado e hash do RulesetManifest."),
                referencia=f"ruleset:{ruleset.ruleset_id}",
                sha256_digest=ruleset.content_hash,
            ),
        ),
        hipoteses=(
            NormativeAssumption(
                identificacao="ASM-RULESET-HASH-NOT-CERTIFICATE",
                descricao=(
                    "O hash identifica conteudo; nao certifica correcao ou "
                    "conformidade normativa."
                ),
            ),
        ),
    )


def _project_target(pacote: InitialReportPackage) -> NormativeFindingTarget:
    return NormativeFindingTarget(
        tipo=NormativeFindingTargetType.PROJETO,
        identificacao="PROJECT-CURRENT",
        rotulo=pacote.projeto.nome,
    )


def _expected_tug_power(pacote: InitialReportPackage) -> Decimal:
    total = Decimal("0")
    for forecast in pacote.memorial_calculo.previsao_carga.ambientes:
        total += forecast.potencia_tug.valor
        for load in forecast.ambiente.cargas:
            if load.tipo == TipoCarga.TUG:
                total += load.potencia_total_va().valor
    return total


def _sum_tug_circuit_power(pacote: InitialReportPackage) -> Decimal:
    total = Decimal("0")
    for circuit in pacote.memorial_calculo.divisao_circuitos.circuitos:
        if circuit.tipo == TipoCircuito.TOMADAS_USO_GERAL:
            total += circuit.potencia_total.valor
    return total


def _primary_source(
    sources: tuple[NormativeSourceReference, ...],
) -> NormativeSourceReference:
    for source in sources:
        if source.identificacao == PRIMARY_NORMATIVE_SOURCE_ID:
            if source.status != NormativeSourceStatus.ADOTADA:
                raise ResidentialReviewValidationError(
                    "a fonte normativa principal deve estar com status ADOTADA."
                )
            return source
    raise ResidentialReviewValidationError(
        f"fonte obrigatoria ausente: {PRIMARY_NORMATIVE_SOURCE_ID}."
    )


def _sorted_sources(value: object) -> tuple[NormativeSourceReference, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ResidentialReviewValidationError(
            "fontes deve ser uma sequencia de NormativeSourceReference."
        )

    result: list[NormativeSourceReference] = []
    identifiers: set[str] = set()
    for item in value:
        if not isinstance(item, NormativeSourceReference):
            raise ResidentialReviewValidationError(
                "fontes contem item de tipo invalido."
            )
        if item.identificacao in identifiers:
            raise ResidentialReviewValidationError(
                "fontes contem identificacoes duplicadas."
            )
        identifiers.add(item.identificacao)
        result.append(item)

    if not result:
        raise ResidentialReviewValidationError("fontes deve possuir ao menos um item.")
    return tuple(sorted(result, key=lambda item: item.identificacao))


def _sorted_findings(value: object) -> tuple[NormativeFinding, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ResidentialReviewValidationError(
            "achados deve ser uma sequencia de NormativeFinding."
        )

    result: list[NormativeFinding] = []
    identifiers: set[str] = set()
    for item in value:
        if not isinstance(item, NormativeFinding):
            raise ResidentialReviewValidationError(
                "achados contem item de tipo invalido."
            )
        if item.identificacao in identifiers:
            raise ResidentialReviewValidationError(
                "achados contem identificacoes duplicadas."
            )
        identifiers.add(item.identificacao)
        result.append(item)

    if not result:
        raise ResidentialReviewValidationError("achados deve possuir ao menos um item.")
    return tuple(sorted(result, key=lambda item: item.identificacao))


def _validate_text(value: object, field_name: str, *, max_length: int) -> str:
    if not isinstance(value, str) or not value:
        raise ResidentialReviewValidationError(
            f"{field_name} deve ser texto nao vazio."
        )
    if value != value.strip():
        raise ResidentialReviewValidationError(
            f"{field_name} nao pode conter espacos externos."
        )
    if len(value) > max_length:
        raise ResidentialReviewValidationError(
            f"{field_name} excede o limite de {max_length} caracteres."
        )
    return value


__all__ = [
    "PRIMARY_NORMATIVE_SOURCE_ID",
    "REVIEW_SCHEMA_VERSION",
    "ResidentialProjectReview",
    "ResidentialReviewContext",
    "ResidentialReviewValidationError",
    "construir_revisao_projeto_residencial",
]
