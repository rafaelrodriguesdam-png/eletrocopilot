"""Controlled property-based pilot for mathematical and structural contracts."""

from __future__ import annotations

import json
import math
from decimal import Decimal

from hypothesis import given, settings

from eletrocopilot.domain.entities import Carga
from eletrocopilot.domain.value_objects import PotenciaVA, TensaoV
from eletrocopilot.engineering.memorial import CalculationLedger, LedgerValue
from eletrocopilot.engineering.specific_loads import (
    calcular_potencia_total_cargas_especificas,
)
from eletrocopilot.presentation.streamlit import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    StreamlitProjectInput,
    build_current_by_circuit_chart_data,
    build_load_type_distribution_chart_data,
    build_power_by_circuit_chart_data,
    build_power_by_environment_chart_data,
    execute_streamlit_mvp_flow,
    export_circuits_csv,
    export_currents_csv,
    export_load_forecast_csv,
    export_preliminary_materials_csv,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)

from .strategies import (
    SpecificLoadCase,
    small_project_inputs,
    small_specific_load_lists,
)


@settings(max_examples=40)
@given(cases=small_specific_load_lists())
def test_specific_load_aggregation_is_independent_of_input_order(
    cases: list[SpecificLoadCase],
) -> None:
    loads = _build_domain_loads(cases)

    original = calcular_potencia_total_cargas_especificas(loads)
    reordered = calcular_potencia_total_cargas_especificas(reversed(loads))
    original_ledger = _ledger_fingerprint(original.ledger)
    reordered_ledger = _ledger_fingerprint(reordered.ledger)

    assert original.potencia_total == reordered.potencia_total
    assert sum(load.quantidade for load in original.cargas) == sum(
        load.quantidade for load in reordered.cargas
    )
    assert original_ledger == reordered_ledger


@settings(max_examples=40)
@given(project=small_project_inputs(min_loads=0, max_loads=3))
def test_canonical_json_round_trip_preserves_valid_project(
    project: StreamlitProjectInput,
) -> None:
    payload = export_streamlit_project_to_json(project)

    imported = import_streamlit_project_from_json(payload)
    canonical_payload = export_streamlit_project_to_json(imported)
    document = json.loads(payload)

    assert imported == project
    assert canonical_payload == payload
    assert document["schema_version"] == STREAMLIT_PROJECT_JSON_SCHEMA_VERSION
    assert isinstance(document["project"]["tensao_padrao_v"], str)
    assert all(
        isinstance(environment["area_m2"], str)
        and isinstance(environment["perimetro_m"], str)
        and all(
            isinstance(load["potencia_va"], str)
            and (load["tensao_v"] is None or isinstance(load["tensao_v"], str))
            for load in environment["cargas"]
        )
        for environment in document["project"]["ambientes"]
    )


@settings(max_examples=20, deadline=500)
@given(project=small_project_inputs(min_loads=1, max_loads=2))
def test_accepted_inputs_produce_finite_bounded_outputs(
    project: StreamlitProjectInput,
) -> None:
    result = execute_streamlit_mvp_flow(project)
    round_trip = import_streamlit_project_from_json(
        export_streamlit_project_to_json(project)
    )
    csv_payloads = (
        export_load_forecast_csv(result),
        export_circuits_csv(result),
        export_currents_csv(result),
        export_preliminary_materials_csv(result),
    )
    chart_groups = (
        build_power_by_environment_chart_data(result),
        build_load_type_distribution_chart_data(result),
        build_current_by_circuit_chart_data(result),
        build_power_by_circuit_chart_data(result),
    )
    decimal_results = (
        result.previsao_carga.potencia_total.valor,
        *(item.potencia_total.valor for item in result.previsao_carga.ambientes),
        *(item.potencia_total.valor for item in result.divisao_circuitos.circuitos),
        *(item.corrente.valor for item in result.correntes_circuitos.circuitos),
    )
    ledgers = (
        result.previsao_carga.ledger,
        result.divisao_circuitos.ledger,
        result.correntes_circuitos.ledger,
        *(item.ledger for item in result.preparacoes_condutores),
    )
    chart_numbers = (
        value
        for group in chart_groups
        for row in group
        for value in row.values()
        if isinstance(value, float)
    )

    assert round_trip == project
    assert all(value.is_finite() for value in decimal_results)
    assert all(_ledger_has_only_finite_decimals(ledger) for ledger in ledgers)
    assert all(math.isfinite(value) for value in chart_numbers)
    assert all(0 < len(payload) < 20_000 for payload in csv_payloads)
    assert 0 < len(result.memorial_markdown) < 50_000
    assert 0 < len(result.lista_materiais_markdown) < 50_000
    assert 0 < len(result.relatorio_consolidado_markdown) < 50_000


def _build_domain_loads(cases: list[SpecificLoadCase]) -> tuple[Carga, ...]:
    return tuple(
        Carga(
            nome=f"Carga {index}",
            tipo=load_type,
            potencia_va=PotenciaVA(power),
            quantidade=quantity,
            tensao_v=TensaoV(voltage) if voltage is not None else None,
        )
        for index, (power, quantity, voltage, load_type) in enumerate(
            cases,
            start=1,
        )
    )


def _ledger_fingerprint(ledger: CalculationLedger) -> tuple[object, ...]:
    return tuple(
        sorted(
            (
                step.titulo,
                tuple(sorted(map(_ledger_value_fingerprint, step.entradas))),
                (
                    (
                        step.formula.expressao,
                        step.formula.variaveis,
                        step.formula.descricao or "",
                    )
                    if step.formula is not None
                    else ()
                ),
                tuple(
                    sorted(
                        (
                            rule.codigo,
                            rule.fonte,
                            rule.titulo or "",
                            rule.versao or "",
                        )
                        for rule in step.regras_aplicadas
                    )
                ),
                _ledger_value_fingerprint(step.resultado),
                step.justificativa_tecnica,
                step.observacoes or "",
            )
            for step in ledger.passos
        )
    )


def _ledger_value_fingerprint(value: LedgerValue | None) -> tuple[str, ...]:
    if value is None:
        return ("", "", "", "")
    return (
        value.nome,
        str(value.valor),
        value.unidade or "",
        value.descricao or "",
    )


def _ledger_has_only_finite_decimals(ledger: CalculationLedger) -> bool:
    for step in ledger.passos:
        for value in (*step.entradas, step.resultado):
            if (
                value is not None
                and isinstance(value.valor, Decimal)
                and not value.valor.is_finite()
            ):
                return False
    return True
