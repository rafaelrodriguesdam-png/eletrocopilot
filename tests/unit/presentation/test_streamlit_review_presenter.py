"""Tests for the read-only Streamlit normative review presenter."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import execute_streamlit_mvp_flow
from eletrocopilot.presentation.streamlit.review_presenter import (
    REVIEW_ALL_SEVERITIES,
    REVIEW_ALL_STATUSES,
    StreamlitReviewView,
    build_streamlit_review_table_rows,
    filter_streamlit_review_findings,
    format_review_severity_filter,
    format_review_status_filter,
)


def _review() -> StreamlitReviewView:
    return execute_streamlit_mvp_flow(build_residential_demo_input()).revisao


def test_presenter_builds_immutable_status_summary() -> None:
    review = _review()

    assert review.resumo.total == len(review.achados)
    assert review.resumo.total == (
        review.resumo.atendidos
        + review.resumo.nao_atendidos
        + review.resumo.pendentes
        + review.resumo.bloqueados
        + review.resumo.nao_aplicaveis
    )
    assert review.ruleset_status == "draft"
    assert review.ruleset_status_rotulo == "Rascunho (DRAFT)"
    assert len(review.ruleset_content_hash) == 64
    assert len(review.fingerprint_digest) == 64

    with pytest.raises(FrozenInstanceError):
        attribute_name = "nome_" + "projeto"
        setattr(review, attribute_name, "alterado")


def test_filters_only_use_presented_fields() -> None:
    review = _review()

    blocked = filter_streamlit_review_findings(
        review.achados,
        status="bloqueado",
    )
    high = filter_streamlit_review_findings(
        review.achados,
        severidade="alta",
    )
    all_findings = filter_streamlit_review_findings(
        review.achados,
        status=REVIEW_ALL_STATUSES,
        severidade=REVIEW_ALL_SEVERITIES,
    )

    assert blocked
    assert all(item.status == "bloqueado" for item in blocked)
    assert high
    assert all(item.severidade == "alta" for item in high)
    assert all_findings == review.achados


def test_table_and_filter_labels_are_friendly() -> None:
    review = _review()
    rows = build_streamlit_review_table_rows(review.achados)

    assert rows
    assert set(rows[0]) == {
        "Achado",
        "Estado",
        "Severidade",
        "Alvo",
        "Revisão humana",
    }
    assert format_review_status_filter("nao_atendido") == "Não atendido"
    assert format_review_status_filter(REVIEW_ALL_STATUSES) == "Todos os estados"
    assert format_review_severity_filter("media") == "Média"
    assert (
        format_review_severity_filter(REVIEW_ALL_SEVERITIES) == "Todas as severidades"
    )


@pytest.mark.parametrize(
    ("status", "severidade"),
    (
        ("desconhecido", REVIEW_ALL_SEVERITIES),
        (REVIEW_ALL_STATUSES, "desconhecida"),
    ),
)
def test_filters_reject_unknown_values(status: str, severidade: str) -> None:
    with pytest.raises(ValueError):
        filter_streamlit_review_findings(
            _review().achados,
            status=status,
            severidade=severidade,
        )
