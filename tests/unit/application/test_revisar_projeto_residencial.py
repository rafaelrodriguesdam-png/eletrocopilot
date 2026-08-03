"""Tests for the central deterministic residential review use case."""

from __future__ import annotations

import ast
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from eletrocopilot.application.dto import AmbienteDTO, CargaDTO, ProjetoDTO
from eletrocopilot.application.use_cases.criar_projeto_residencial import (
    CriarProjetoResidencial,
)
from eletrocopilot.application.use_cases.revisar_projeto_residencial import (
    RevisarProjetoResidencial,
)
from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import (
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import calcular_correntes_divisao_circuitos
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import calcular_previsao_carga_projeto
from eletrocopilot.engineering.materials import gerar_lista_materiais_inicial
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatus,
    gerar_memorial_calculo_inicial,
    registrar_bloqueio_dimensionamento_condutor,
)
from eletrocopilot.engineering.provenance import RulesetStatus
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.reports import (
    InitialReportPackage,
    gerar_pacote_relatorios_inicial,
)
from eletrocopilot.engineering.review import (
    NormativeFinding,
    NormativeFindingStatus,
    NormativeSourceReference,
    NormativeSourceStatus,
    ResidentialProjectReview,
    ResidentialReviewContext,
    ResidentialReviewValidationError,
    construir_revisao_projeto_residencial,
)
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_MANIFEST,
)


def _source() -> NormativeSourceReference:
    return NormativeSourceReference(
        identificacao="SRC-NBR5410-MVP",
        titulo="ABNT NBR 5410",
        edicao="2004, versao corrigida 2008",
        referencia_controlada="metadados internos controlados do MVP",
        status=NormativeSourceStatus.ADOTADA,
    )


def _build_package(
    *,
    generated_at: datetime,
    include_cooking_service: bool = True,
) -> InitialReportPackage:
    ambientes = [
        AmbienteDTO(
            nome="Sala",
            tipo=TipoAmbiente.SALA,
            area_m2=Decimal("12"),
            perimetro_m=Decimal("14"),
        )
    ]
    if include_cooking_service:
        ambientes.append(
            AmbienteDTO(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=[
                    CargaDTO(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    )
                ],
            )
        )

    projeto = CriarProjetoResidencial().executar(
        ProjetoDTO(
            nome="Casa Revisao",
            tensao_padrao_v=Decimal("127"),
            ambientes=ambientes,
        )
    )
    previsao = calcular_previsao_carga_projeto(projeto)
    divisao = dividir_circuitos_residenciais(projeto)
    correntes = calcular_correntes_divisao_circuitos(divisao)
    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )
    preparacoes = tuple(
        preparar_dimensionamento_condutor(corrente, criterios)
        for corrente in correntes.circuitos
    )

    statuses: list[ConductorSizingMemorialStatus] = []
    for preparacao in preparacoes:
        try:
            dimensionar_condutor_preliminar(preparacao)
        except EngineeringCalculationError as error:
            statuses.append(
                registrar_bloqueio_dimensionamento_condutor(
                    preparacao,
                    error,
                )
            )
        else:
            raise AssertionError(
                "a politica padrao deveria bloquear o dimensionamento."
            )

    status_tuple = tuple(statuses)
    memorial = gerar_memorial_calculo_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        preparacoes_condutores=preparacoes,
        status_dimensionamento_condutores=status_tuple,
    )
    materials = gerar_lista_materiais_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        status_dimensionamento_condutores=status_tuple,
    )
    return gerar_pacote_relatorios_inicial(
        memorial_calculo=memorial,
        lista_materiais=materials,
        gerado_em=generated_at,
    )


def _review(package: InitialReportPackage) -> ResidentialProjectReview:
    fingerprint = create_residential_project_fingerprint(
        package.projeto,
        project_schema_version="1.0",
    )
    return RevisarProjetoResidencial().executar(
        pacote=package,
        fingerprint=fingerprint,
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        fontes=(_source(),),
    )


def _finding(
    review: ResidentialProjectReview,
    identification: str,
) -> NormativeFinding:
    return next(item for item in review.achados if item.identificacao == identification)


def test_use_case_builds_sorted_immutable_findings() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))

    review = _review(package)

    identifiers = [item.identificacao for item in review.achados]
    assert identifiers == sorted(identifiers)
    assert len(review.achados) == (
        4 + len(package.memorial_calculo.divisao_circuitos.circuitos)
    )
    assert review.ruleset.status == RulesetStatus.DRAFT
    assert review.nome_projeto == "Casa Revisao"


def test_equivalent_runs_ignore_generated_at_and_random_ledger_metadata() -> None:
    first_package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))
    second_package = _build_package(
        generated_at=datetime(2026, 8, 3, 8, 30, tzinfo=UTC)
    )

    first = _review(first_package)
    second = _review(second_package)

    assert first == second
    assert first.fingerprint.fingerprint_digest == (
        second.fingerprint.fingerprint_digest
    )


def test_mixed_tug_groups_are_reported_as_not_met() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))
    division = package.memorial_calculo.divisao_circuitos
    general = next(
        item for item in division.circuitos if item.identificacao == "CIR-TUG-GER-01"
    )
    cooking_service = next(
        item for item in division.circuitos if item.identificacao == "CIR-TUG-CS-01"
    )
    mixed = replace(
        general,
        ambientes=general.ambientes + cooking_service.ambientes,
    )
    changed_circuits = tuple(
        mixed if item.identificacao == general.identificacao else item
        for item in division.circuitos
    )
    changed_division = replace(division, circuitos=changed_circuits)
    changed_memorial = replace(
        package.memorial_calculo,
        divisao_circuitos=changed_division,
    )
    changed_package = replace(
        package,
        memorial_calculo=changed_memorial,
    )

    review = _review(changed_package)

    finding = _finding(review, "FND-CAP-TUG-SEGREGATION")
    assert finding.status == NormativeFindingStatus.NAO_ATENDIDO


def test_single_tug_group_is_not_applicable() -> None:
    package = _build_package(
        generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC),
        include_cooking_service=False,
    )

    review = _review(package)

    finding = _finding(review, "FND-CAP-TUG-SEGREGATION")
    assert finding.status == NormativeFindingStatus.NAO_APLICAVEL


def test_each_circuit_has_one_conductor_finding() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))

    review = _review(package)

    conductor_findings = tuple(
        item for item in review.achados if item.capacidade_id == "CAP-CONDUCTOR-SIZING"
    )
    circuit_ids = {
        item.identificacao
        for item in package.memorial_calculo.divisao_circuitos.circuitos
    }
    target_ids = {item.alvo.identificacao for item in conductor_findings}
    assert target_ids == circuit_ids
    assert all(
        item.status == NormativeFindingStatus.BLOQUEADO for item in conductor_findings
    )
    assert all(len(item.dependencias_bloqueantes) == 1 for item in conductor_findings)


def test_voltage_origin_and_draft_ruleset_are_explicit() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))

    review = _review(package)

    assert (
        _finding(review, "FND-CAP-VOLTAGE-PROVENANCE").status
        == NormativeFindingStatus.ATENDIDO
    )
    assert (
        _finding(review, "FND-RULESET-REVIEW-STATE").status
        == NormativeFindingStatus.PENDENTE
    )


def test_context_rejects_missing_primary_source() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))
    fingerprint = create_residential_project_fingerprint(
        package.projeto,
        project_schema_version="1.0",
    )
    other_source = replace(_source(), identificacao="SRC-OTHER")

    context = ResidentialReviewContext(
        pacote=package,
        fingerprint=fingerprint,
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        fontes=(other_source,),
    )

    with pytest.raises(
        ResidentialReviewValidationError,
        match="fonte obrigatoria ausente",
    ):
        construir_revisao_projeto_residencial(context)


def test_context_rejects_fingerprint_from_different_ruleset() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))
    fingerprint = create_residential_project_fingerprint(
        package.projeto,
        project_schema_version="1.0",
    )
    other_ruleset = replace(
        RESIDENTIAL_RULESET_MANIFEST,
        source_revision="revisao-divergente",
    )
    context = ResidentialReviewContext(
        pacote=package,
        fingerprint=fingerprint,
        ruleset=other_ruleset,
        fontes=(_source(),),
    )

    with pytest.raises(
        ResidentialReviewValidationError,
        match="rulesets diferentes",
    ):
        construir_revisao_projeto_residencial(context)


def test_context_rejects_inconsistent_circuit_collections() -> None:
    package = _build_package(generated_at=datetime(2026, 8, 2, 21, 0, tzinfo=UTC))
    currents = package.memorial_calculo.correntes_circuitos
    changed_currents = replace(currents, circuitos=currents.circuitos[1:])
    changed_memorial = replace(
        package.memorial_calculo,
        correntes_circuitos=changed_currents,
    )
    changed_package = replace(package, memorial_calculo=changed_memorial)
    fingerprint = create_residential_project_fingerprint(
        package.projeto,
        project_schema_version="1.0",
    )
    context = ResidentialReviewContext(
        pacote=changed_package,
        fingerprint=fingerprint,
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        fontes=(_source(),),
    )

    with pytest.raises(
        ResidentialReviewValidationError,
        match="mesmas identificacoes",
    ):
        construir_revisao_projeto_residencial(context)


def test_core_review_does_not_import_outer_layers() -> None:
    root = Path(__file__).parents[3] / "src" / "eletrocopilot"
    paths = (
        root / "engineering" / "review" / "residential.py",
        root / "application" / "use_cases" / "revisar_projeto_residencial.py",
    )
    forbidden_modules = (
        "streamlit",
        "pydantic",
        "eletrocopilot.presentation",
        "eletrocopilot.infrastructure",
        "sqlalchemy",
        "sqlite3",
    )

    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        imported_modules: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                imported_modules.append(node.module)

        for imported_module in imported_modules:
            for forbidden_module in forbidden_modules:
                assert not (
                    imported_module == forbidden_module
                    or imported_module.startswith(f"{forbidden_module}.")
                ), (path, imported_module)
