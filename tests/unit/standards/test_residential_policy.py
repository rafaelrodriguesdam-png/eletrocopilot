"""Tests for residential policy parameters and environment taxonomy."""

from dataclasses import replace

import pytest

from eletrocopilot.domain.enums import TipoAmbiente, TipoCircuito
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.standards.nbr5410.references import (
    INTERNAL_REFERENCES,
    NORMATIVE_REFERENCES,
    NORMATIVE_SOURCE_REGISTRATION,
)
from eletrocopilot.standards.nbr5410.residential import (
    RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
    TUG_POWER_POLICY,
    TUG_QUANTITY_POLICY,
)
from eletrocopilot.standards.nbr5410.version import (
    FULL_STANDARD_IMPLEMENTED,
    IMPLEMENTED_CAPABILITIES,
    LOAD_FORECAST_IMPLEMENTED,
    STANDARD_EDITION,
    STANDARD_EDITION_YEAR,
    STANDARD_NAME,
    STANDARD_REFERENCE_USE,
    STANDARD_SCOPE_LIMITATION,
)


def test_taxonomia_residencial_suportada_e_explicita() -> None:
    assert set(TipoAmbiente) == {
        TipoAmbiente.AREA_SERVICO,
        TipoAmbiente.BANHEIRO,
        TipoAmbiente.COPA,
        TipoAmbiente.COPA_COZINHA,
        TipoAmbiente.COZINHA,
        TipoAmbiente.COZINHA_AREA_SERVICO,
        TipoAmbiente.ANALOGO_COZINHA_SERVICO,
        TipoAmbiente.DORMITORIO,
        TipoAmbiente.GARAGEM,
        TipoAmbiente.LAVANDERIA,
        TipoAmbiente.OUTRO,
        TipoAmbiente.SALA,
        TipoAmbiente.VARANDA,
    }


def test_taxonomia_de_circuitos_nao_inclui_misto_na_fase_4() -> None:
    assert set(TipoCircuito) == {
        TipoCircuito.ILUMINACAO,
        TipoCircuito.TOMADAS_USO_GERAL,
        TipoCircuito.USO_ESPECIFICO,
    }


def test_politicas_de_tug_cobrem_toda_taxonomia_sem_sobreposicao() -> None:
    quantity_groups = (
        TUG_QUANTITY_POLICY.cooking_service_types,
        TUG_QUANTITY_POLICY.general_perimeter_types,
        TUG_QUANTITY_POLICY.fixed_one_point_types,
    )
    power_groups = (
        TUG_POWER_POLICY.higher_power_types,
        TUG_POWER_POLICY.standard_power_types,
    )

    assert set().union(*quantity_groups) == set(TipoAmbiente)
    assert sum(len(group) for group in quantity_groups) == len(TipoAmbiente)
    assert set().union(*power_groups) == set(TipoAmbiente)
    assert sum(len(group) for group in power_groups) == len(TipoAmbiente)


def test_politica_rejeita_tipo_sem_criterio() -> None:
    with pytest.raises(DomainValidationError, match="nao cobre"):
        replace(
            TUG_QUANTITY_POLICY,
            cooking_service_types=(
                TUG_QUANTITY_POLICY.cooking_service_types - {TipoAmbiente.COPA}
            ),
        )


def test_politica_rejeita_tipo_em_criterios_sobrepostos() -> None:
    with pytest.raises(DomainValidationError, match="mais de um criterio"):
        replace(
            TUG_POWER_POLICY,
            standard_power_types=(
                TUG_POWER_POLICY.standard_power_types | {TipoAmbiente.BANHEIRO}
            ),
        )


def test_metadados_nao_declaram_implementacao_integral_da_norma() -> None:
    expected_capabilities = {
        "corrente_aparente_circuito",
        "divisao_logica_circuitos",
        "governanca_carga_dados_condutores",
        "parametrizacao_condutores_estruturada",
        "potencia_minima_iluminacao",
        "potencia_total_cargas_especificas",
        "preparacao_dimensionamento_condutores",
        "selecao_preliminar_condutores_parametrizada",
        "previsao_carga_ambiente",
        "previsao_carga_projeto",
        "quantidade_minima_tug",
        "potencia_minima_tug",
        "registro_fonte_normativa_plano_parametrizacao",
    }

    assert LOAD_FORECAST_IMPLEMENTED is True
    assert FULL_STANDARD_IMPLEMENTED is False
    assert expected_capabilities == IMPLEMENTED_CAPABILITIES


def test_politica_de_divisao_de_circuitos_e_logica_e_restrita() -> None:
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.lighting_circuit_type == (
        TipoCircuito.ILUMINACAO
    )
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.tug_circuit_type == (
        TipoCircuito.TOMADAS_USO_GERAL
    )
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.specific_load_circuit_type == (
        TipoCircuito.USO_ESPECIFICO
    )
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.group_lighting_in_single_circuit is True
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.separate_cooking_service_tug is True
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.one_specific_load_per_circuit is True
    assert RESIDENTIAL_CIRCUIT_DIVISION_POLICY.reference.fonte == "EletroCopilot"


def test_referencias_normativas_e_internas_ficam_separadas() -> None:
    assert all(item.fonte == "ABNT NBR 5410" for item in NORMATIVE_REFERENCES)
    assert all(item.fonte == "EletroCopilot" for item in INTERNAL_REFERENCES)
    assert all(item.edicao_fonte == STANDARD_EDITION for item in NORMATIVE_REFERENCES)
    assert all(item.edicao_fonte is None for item in INTERNAL_REFERENCES)


def test_fonte_normativa_adotada_esta_registrada_sem_conformidade_integral() -> None:
    assert STANDARD_NAME == "ABNT NBR 5410"
    assert STANDARD_EDITION_YEAR == 2004
    assert "2008" in STANDARD_EDITION
    assert STANDARD_REFERENCE_USE == "referencia tecnica do MVP"
    assert STANDARD_SCOPE_LIMITATION == (
        "nao representa implementacao completa da NBR 5410"
    )
    assert NORMATIVE_SOURCE_REGISTRATION in INTERNAL_REFERENCES
    assert NORMATIVE_SOURCE_REGISTRATION.fonte == "EletroCopilot"
