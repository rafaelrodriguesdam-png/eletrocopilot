"""Contract tests for immutable normative finding models."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import cast

import pytest

from eletrocopilot.engineering.review import (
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
    NormativeFindingValidationError,
    NormativeSourceReference,
    NormativeSourceStatus,
)


def _source(identificacao: str = "SRC-NBR5410-MVP") -> NormativeSourceReference:
    return NormativeSourceReference(
        identificacao=identificacao,
        titulo="ABNT NBR 5410",
        edicao="2004, versao corrigida 2008",
        referencia_controlada="clausula interna controlada",
        status=NormativeSourceStatus.ADOTADA,
    )


def _evidence(identificacao: str = "EVD-LEDGER-CIRCUIT") -> NormativeEvidence:
    return NormativeEvidence(
        identificacao=identificacao,
        tipo=NormativeEvidenceKind.LEDGER,
        descricao="Passo deterministico registrado no Calculation Ledger.",
        referencia="ledger:circuit-division",
        sha256_digest="a" * 64,
    )


def _dependency(
    identificacao: str = "DEP-OFFICIAL-AMPACITY-DATA",
) -> BlockingDependency:
    return BlockingDependency(
        identificacao=identificacao,
        tipo=BlockingDependencyKind.PARAMETRIZACAO,
        descricao="Dados oficiais ou licenciados ainda nao parametrizados.",
    )


def _finding(
    *,
    status: NormativeFindingStatus = NormativeFindingStatus.ATENDIDO,
    sources: tuple[NormativeSourceReference, ...] | None = None,
    evidences: tuple[NormativeEvidence, ...] | None = None,
    assumptions: tuple[NormativeAssumption, ...] = (),
    dependencies: tuple[BlockingDependency, ...] = (),
) -> NormativeFinding:
    return NormativeFinding(
        identificacao="FND-CAP-TUG-SEGREGATION",
        capacidade_id="CAP-TUG-SEGREGATION",
        titulo="Segregacao preliminar das TUG",
        descricao="Verifica a separacao funcional implementada no escopo atual.",
        status=status,
        severidade=NormativeFindingSeverity.ALTA,
        estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
        alvo=NormativeFindingTarget(
            tipo=NormativeFindingTargetType.PROJETO,
            identificacao="PROJECT-CURRENT",
            rotulo="Projeto residencial em revisao",
        ),
        fontes=sources if sources is not None else (_source(),),
        evidencias=evidences if evidences is not None else (_evidence(),),
        hipoteses=assumptions,
        dependencias_bloqueantes=dependencies,
    )


def test_models_are_immutable() -> None:
    finding = _finding()

    with pytest.raises(FrozenInstanceError):
        finding.titulo = "Alterado"  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        finding.fontes[0].titulo = "Alterado"  # type: ignore[misc]


def test_collections_are_converted_to_sorted_tuples() -> None:
    source_a = _source("SRC-A")
    source_b = _source("SRC-B")
    evidence_a = _evidence("EVD-A")
    evidence_b = _evidence("EVD-B")
    assumption_a = NormativeAssumption("ASM-A", "Hipotese A.")
    assumption_b = NormativeAssumption("ASM-B", "Hipotese B.")

    finding = NormativeFinding(
        identificacao="FND-CAP-TUG-SEGREGATION",
        capacidade_id="CAP-TUG-SEGREGATION",
        titulo="Segregacao preliminar das TUG",
        descricao="Verifica a separacao funcional implementada no escopo atual.",
        status=NormativeFindingStatus.ATENDIDO,
        severidade=NormativeFindingSeverity.ALTA,
        estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
        alvo=NormativeFindingTarget(
            NormativeFindingTargetType.PROJETO,
            "PROJECT-CURRENT",
        ),
        fontes=cast(tuple[NormativeSourceReference, ...], [source_b, source_a]),
        evidencias=cast(tuple[NormativeEvidence, ...], [evidence_b, evidence_a]),
        hipoteses=cast(
            tuple[NormativeAssumption, ...],
            [assumption_b, assumption_a],
        ),
    )

    assert isinstance(finding.fontes, tuple)
    assert [item.identificacao for item in finding.fontes] == ["SRC-A", "SRC-B"]
    assert [item.identificacao for item in finding.evidencias] == ["EVD-A", "EVD-B"]
    assert [item.identificacao for item in finding.hipoteses] == ["ASM-A", "ASM-B"]


def test_construction_order_does_not_change_result() -> None:
    sources = (_source("SRC-A"), _source("SRC-B"))
    evidences = (_evidence("EVD-A"), _evidence("EVD-B"))

    first = _finding(sources=sources, evidences=evidences)
    second = _finding(
        sources=tuple(reversed(sources)),
        evidences=tuple(reversed(evidences)),
    )

    assert first == second


@pytest.mark.parametrize(
    ("field", "invalid"),
    [
        ("identificacao", "finding-1"),
        ("capacidade_id", "TUG-SEGREGATION"),
    ],
)
def test_finding_rejects_invalid_identifiers(field: str, invalid: str) -> None:
    values: dict[str, object] = {
        "identificacao": "FND-CAP-TUG-SEGREGATION",
        "capacidade_id": "CAP-TUG-SEGREGATION",
    }
    values[field] = invalid

    with pytest.raises(NormativeFindingValidationError, match="formato invalido"):
        NormativeFinding(
            identificacao=cast(str, values["identificacao"]),
            capacidade_id=cast(str, values["capacidade_id"]),
            titulo="Segregacao preliminar das TUG",
            descricao="Verifica a separacao funcional implementada.",
            status=NormativeFindingStatus.ATENDIDO,
            severidade=NormativeFindingSeverity.ALTA,
            estado_revisao=FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
            alvo=NormativeFindingTarget(
                NormativeFindingTargetType.PROJETO,
                "PROJECT-CURRENT",
            ),
            fontes=(_source(),),
            evidencias=(_evidence(),),
        )


@pytest.mark.parametrize(
    "field",
    ["status", "severidade", "estado_revisao"],
)
def test_finding_rejects_strings_instead_of_enums(field: str) -> None:
    values: dict[str, object] = {
        "status": NormativeFindingStatus.ATENDIDO,
        "severidade": NormativeFindingSeverity.ALTA,
        "estado_revisao": FindingReviewStatus.PENDENTE_REVISAO_HUMANA,
    }
    values[field] = "atendido"

    with pytest.raises(NormativeFindingValidationError, match="instancia"):
        NormativeFinding(
            identificacao="FND-CAP-TUG-SEGREGATION",
            capacidade_id="CAP-TUG-SEGREGATION",
            titulo="Segregacao preliminar das TUG",
            descricao="Verifica a separacao funcional implementada.",
            status=cast(NormativeFindingStatus, values["status"]),
            severidade=cast(NormativeFindingSeverity, values["severidade"]),
            estado_revisao=cast(FindingReviewStatus, values["estado_revisao"]),
            alvo=NormativeFindingTarget(
                NormativeFindingTargetType.PROJETO,
                "PROJECT-CURRENT",
            ),
            fontes=(_source(),),
            evidencias=(_evidence(),),
        )


def test_blocked_finding_requires_dependency() -> None:
    with pytest.raises(NormativeFindingValidationError, match="deve possuir"):
        _finding(status=NormativeFindingStatus.BLOQUEADO)


def test_non_blocked_finding_rejects_blocking_dependency() -> None:
    with pytest.raises(NormativeFindingValidationError, match="somente achado"):
        _finding(dependencies=(_dependency(),))


def test_blocked_finding_accepts_sorted_dependencies() -> None:
    dependency_a = _dependency("DEP-A")
    dependency_b = _dependency("DEP-B")

    finding = _finding(
        status=NormativeFindingStatus.BLOQUEADO,
        dependencies=(dependency_b, dependency_a),
    )

    assert [item.identificacao for item in finding.dependencias_bloqueantes] == [
        "DEP-A",
        "DEP-B",
    ]


@pytest.mark.parametrize(
    ("sources", "evidences", "message"),
    [
        ((), (_evidence(),), "fontes"),
        ((_source(),), (), "evidencias"),
    ],
)
def test_finding_requires_source_and_evidence(
    sources: tuple[NormativeSourceReference, ...],
    evidences: tuple[NormativeEvidence, ...],
    message: str,
) -> None:
    with pytest.raises(NormativeFindingValidationError, match=message):
        _finding(sources=sources, evidences=evidences)


def test_duplicate_identifications_are_rejected() -> None:
    source = _source()

    with pytest.raises(NormativeFindingValidationError, match="duplicadas"):
        _finding(sources=(source, source))


def test_evidence_rejects_invalid_sha256() -> None:
    with pytest.raises(NormativeFindingValidationError, match="sha256_digest"):
        NormativeEvidence(
            identificacao="EVD-INVALID-HASH",
            tipo=NormativeEvidenceKind.FINGERPRINT,
            descricao="Fingerprint de calculo.",
            referencia="fingerprint:current",
            sha256_digest="ABC123",
        )


def test_text_with_external_spaces_is_rejected() -> None:
    with pytest.raises(NormativeFindingValidationError, match="espacos externos"):
        NormativeAssumption(
            identificacao="ASM-TEXT",
            descricao=" texto com espaco ",
        )


def test_models_do_not_import_outer_layers() -> None:
    source = (
        Path(__file__).parents[3]
        / "src"
        / "eletrocopilot"
        / "engineering"
        / "review"
        / "models.py"
    ).read_text(encoding="utf-8")

    for forbidden in ("streamlit", "pydantic", "infrastructure", "database"):
        assert forbidden not in source
