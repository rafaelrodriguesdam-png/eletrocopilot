"""Regression tests backed by independently derived reference cases."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga, TipoCircuito
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.domain.value_objects import (
    AreaM2,
    PerimetroM,
    PotenciaVA,
    TensaoV,
)
from eletrocopilot.engineering.circuits import (
    CircuitLoad,
    SuggestedCircuit,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.currents import (
    calcular_corrente_circuito,
    calcular_correntes_divisao_circuitos,
)
from eletrocopilot.engineering.lighting import calcular_potencia_minima_iluminacao
from eletrocopilot.engineering.load_forecast import calcular_previsao_carga_ambiente
from eletrocopilot.engineering.memorial import CalculationLedger
from eletrocopilot.engineering.outlets import (
    calcular_potencia_minima_tug,
    calcular_quantidade_minima_tug,
)
from eletrocopilot.engineering.specific_loads import (
    calcular_potencia_total_cargas_especificas,
)

from .fixture_contract import (
    LedgerExpectation,
    ReferenceCase,
    ReferenceCaseFixtureError,
    load_reference_cases,
    load_reference_document,
    parse_reference_document,
)

REFERENCE_CASES = load_reference_cases()


@dataclass(frozen=True, slots=True)
class ObservedReferenceCase:
    """Values and stable ledgers observed from the real deterministic engine."""

    values: dict[str, Decimal]
    metadata: dict[str, object]
    ledgers: dict[str, CalculationLedger]


@pytest.mark.parametrize(
    "reference_case",
    REFERENCE_CASES,
    ids=lambda case: case.case_id,
)
def test_reference_case_matches_real_engine(reference_case: ReferenceCase) -> None:
    """Compare real engine observations with fixed, pre-derived expectations."""

    observed = _execute_reference_case(reference_case)

    assert set(observed.values) == set(reference_case.expected), reference_case.case_id
    for name, expected in reference_case.expected.items():
        assert observed.values[name] == Decimal(
            expected
        ), f"{reference_case.case_id}: resultado divergente em {name}"

    assert (
        observed.metadata == reference_case.expected_metadata
    ), f"{reference_case.case_id}: metadados observados divergentes"
    for expectation in reference_case.ledger_expectations:
        _assert_ledger_expectation(reference_case, observed, expectation)


def test_fixture_has_unique_stable_case_ids() -> None:
    case_ids = [case.case_id for case in REFERENCE_CASES]

    assert len(case_ids) == len(set(case_ids))
    assert all(case_id.startswith("REF-") for case_id in case_ids)


def test_fixture_cases_are_human_reviewed() -> None:
    assert {case.review_status for case in REFERENCE_CASES} == {"human_reviewed"}


def test_fixture_rejects_duplicate_case_id() -> None:
    document = load_reference_document()
    cases = _raw_cases(document)
    cases.append(deepcopy(cases[0]))

    with pytest.raises(ReferenceCaseFixtureError, match="case_id duplicado"):
        parse_reference_document(document)


def test_fixture_rejects_missing_required_field() -> None:
    document = load_reference_document()
    _first_raw_case(document).pop("purpose")

    with pytest.raises(ReferenceCaseFixtureError, match="campos ausentes"):
        parse_reference_document(document)


def test_fixture_rejects_invalid_expected_decimal() -> None:
    document = load_reference_document()
    expected = _raw_mapping(_first_raw_case(document)["expected"])
    expected["total_power_va"] = "nao-e-decimal"

    with pytest.raises(ReferenceCaseFixtureError, match="Decimal esperado invalido"):
        parse_reference_document(document)


def test_fixture_rejects_empty_derivation() -> None:
    document = load_reference_document()
    _first_raw_case(document)["derivation"] = "   "

    with pytest.raises(ReferenceCaseFixtureError, match="derivation"):
        parse_reference_document(document)


def test_fixture_rejects_empty_formula() -> None:
    document = load_reference_document()
    _first_raw_case(document)["formula"] = ""

    with pytest.raises(ReferenceCaseFixtureError, match="formula"):
        parse_reference_document(document)


def test_fixture_rejects_missing_repository_reference() -> None:
    document = load_reference_document()
    _first_raw_case(document)["repository_references"] = []

    with pytest.raises(ReferenceCaseFixtureError, match="repository_references"):
        parse_reference_document(document)


def test_fixture_rejects_invalid_review_status() -> None:
    document = load_reference_document()
    _first_raw_case(document)["review_status"] = "officially_verified"

    with pytest.raises(ReferenceCaseFixtureError, match="review_status invalido"):
        parse_reference_document(document)


def test_fixture_rejects_missing_ledger_expectation_field() -> None:
    document = load_reference_document()
    ledger_expectations = _required_list(
        _first_raw_case(document),
        "ledger_expectations",
    )
    _raw_mapping(ledger_expectations[0]).pop("rule_source")

    with pytest.raises(ReferenceCaseFixtureError, match="campos ausentes"):
        parse_reference_document(document)


def test_fixture_rejects_extra_ledger_expectation_field() -> None:
    document = load_reference_document()
    ledger_expectations = _required_list(
        _first_raw_case(document),
        "ledger_expectations",
    )
    _raw_mapping(ledger_expectations[0])["step_index"] = 0

    with pytest.raises(ReferenceCaseFixtureError, match="campos extras"):
        parse_reference_document(document)


def test_fixture_rejects_timestamp() -> None:
    document = load_reference_document()
    inputs = _raw_mapping(_first_raw_case(document)["inputs"])
    inputs["observation"] = "2026-07-22T12:00:00Z"

    with pytest.raises(ReferenceCaseFixtureError, match="timestamp"):
        parse_reference_document(document)


def test_fixture_rejects_absolute_path() -> None:
    document = load_reference_document()
    inputs = _raw_mapping(_first_raw_case(document)["inputs"])
    inputs["source_file"] = "C:\\private\\reference.json"

    with pytest.raises(ReferenceCaseFixtureError, match="caminho absoluto"):
        parse_reference_document(document)


def _execute_reference_case(reference_case: ReferenceCase) -> ObservedReferenceCase:
    executors = {
        "specific_load_unit_power": _execute_specific_load_case,
        "specific_load_aggregation": _execute_specific_load_case,
        "specific_load_quantity_boundary": _execute_specific_load_case,
        "lighting_minimum_power": _execute_lighting_case,
        "tug_minimum_quantity": _execute_tug_quantity_case,
        "tug_minimum_power": _execute_tug_power_case,
        "circuit_apparent_current": _execute_current_case,
        "composite_environment_circuit_current": _execute_composite_case,
    }
    executor = executors.get(reference_case.capability)
    assert (
        executor is not None
    ), f"{reference_case.case_id}: capability sem executor de referencia"
    return executor(reference_case)


def _execute_specific_load_case(
    reference_case: ReferenceCase,
) -> ObservedReferenceCase:
    loads = _build_loads(_required_list(reference_case.inputs, "loads"))
    result = calcular_potencia_total_cargas_especificas(loads)
    metadata: dict[str, object] = (
        {"maximum_quantity": MAX_LOAD_QUANTITY}
        if reference_case.capability == "specific_load_quantity_boundary"
        else {}
    )
    return ObservedReferenceCase(
        values={"total_power_va": result.potencia_total.valor},
        metadata=metadata,
        ledgers={"specific": result.ledger},
    )


def _execute_lighting_case(reference_case: ReferenceCase) -> ObservedReferenceCase:
    result = calcular_potencia_minima_iluminacao(
        AreaM2(_required_decimal(reference_case.inputs, "area_m2"))
    )
    return ObservedReferenceCase(
        values={"lighting_power_va": result.potencia.valor},
        metadata={},
        ledgers={"lighting": result.ledger},
    )


def _execute_tug_quantity_case(
    reference_case: ReferenceCase,
) -> ObservedReferenceCase:
    result = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente(
            _required_string(reference_case.inputs, "environment_type")
        ),
        area=AreaM2(_required_decimal(reference_case.inputs, "area_m2")),
        perimetro=PerimetroM(_required_decimal(reference_case.inputs, "perimeter_m")),
    )
    return ObservedReferenceCase(
        values={"tug_quantity": Decimal(result.quantidade)},
        metadata={},
        ledgers={"tug_quantity": result.ledger},
    )


def _execute_tug_power_case(reference_case: ReferenceCase) -> ObservedReferenceCase:
    result = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente(
            _required_string(reference_case.inputs, "environment_type")
        ),
        quantidade_tug=_required_integer(reference_case.inputs, "quantity"),
    )
    return ObservedReferenceCase(
        values={"tug_power_va": result.potencia.valor},
        metadata={},
        ledgers={"tug_power": result.ledger},
    )


def _execute_current_case(reference_case: ReferenceCase) -> ObservedReferenceCase:
    environment = Ambiente(
        nome="Ambiente do caso de corrente",
        tipo=TipoAmbiente.OUTRO,
        area_m2=AreaM2(Decimal("1")),
        perimetro_m=PerimetroM(Decimal("4")),
    )
    power = PotenciaVA(_required_decimal(reference_case.inputs, "apparent_power_va"))
    circuit_load = CircuitLoad(
        nome="Carga do caso de corrente",
        tipo=TipoCarga.TUE,
        ambiente=environment,
        potencia_total=power,
        quantidade=1,
        origem="caso_referencia",
    )
    circuit = SuggestedCircuit(
        identificacao=_required_string(reference_case.inputs, "circuit_id"),
        tipo=TipoCircuito(_required_string(reference_case.inputs, "circuit_type")),
        ambientes=(environment,),
        cargas=(circuit_load,),
        potencia_total=power,
        justificativa_tecnica="Circuito minimo para caso de referencia.",
        ledger=CalculationLedger(contexto="Circuito do caso de referencia"),
        tensao_v=TensaoV(_required_decimal(reference_case.inputs, "voltage_v")),
    )
    result = calcular_corrente_circuito(circuit)
    return ObservedReferenceCase(
        values={"current_a": result.corrente.valor},
        metadata={"voltage_origin": result.origem_tensao},
        ledgers={"current": result.ledger},
    )


def _execute_composite_case(reference_case: ReferenceCase) -> ObservedReferenceCase:
    environment_data = _required_mapping(reference_case.inputs, "environment")
    environment = Ambiente(
        nome=_required_string(environment_data, "name"),
        tipo=TipoAmbiente(_required_string(environment_data, "type")),
        area_m2=AreaM2(_required_decimal(environment_data, "area_m2")),
        perimetro_m=PerimetroM(_required_decimal(environment_data, "perimeter_m")),
        cargas=_build_loads(_required_list(environment_data, "loads")),
    )
    project = Projeto(
        nome=_required_string(reference_case.inputs, "project_name"),
        ambientes=[environment],
        tensao_padrao_v=TensaoV(
            _required_decimal(reference_case.inputs, "default_voltage_v")
        ),
    )

    forecast = calcular_previsao_carga_ambiente(environment)
    division = dividir_circuitos_residenciais(project)
    currents = calcular_correntes_divisao_circuitos(division)
    circuits = {circuit.tipo: circuit for circuit in division.circuitos}
    current_results = {current.tipo: current for current in currents.circuitos}
    specific_current = current_results[TipoCircuito.USO_ESPECIFICO]

    return ObservedReferenceCase(
        values={
            "lighting_power_va": forecast.potencia_iluminacao.valor,
            "tug_quantity": Decimal(forecast.quantidade_tug),
            "tug_power_va": forecast.potencia_tug.valor,
            "specific_power_va": _required_power_value(
                forecast.potencia_cargas_especificas
            ),
            "environment_total_va": forecast.potencia_total.valor,
            "lighting_circuit_va": circuits[
                TipoCircuito.ILUMINACAO
            ].potencia_total.valor,
            "tug_circuit_va": circuits[
                TipoCircuito.TOMADAS_USO_GERAL
            ].potencia_total.valor,
            "specific_circuit_va": circuits[
                TipoCircuito.USO_ESPECIFICO
            ].potencia_total.valor,
            "lighting_current_a": current_results[
                TipoCircuito.ILUMINACAO
            ].corrente.valor,
            "tug_current_a": current_results[
                TipoCircuito.TOMADAS_USO_GERAL
            ].corrente.valor,
            "specific_current_a": specific_current.corrente.valor,
        },
        metadata={
            "circuit_ids": [circuit.identificacao for circuit in division.circuitos],
            "specific_voltage_origin": specific_current.origem_tensao,
        },
        ledgers={
            "forecast": forecast.ledger,
            "division": division.ledger,
            "current_specific": specific_current.ledger,
        },
    )


def _build_loads(raw_loads: list[object]) -> list[Carga]:
    loads: list[Carga] = []
    for index, raw_load in enumerate(raw_loads):
        item = _raw_mapping(raw_load)
        voltage = item.get("voltage_v")
        loads.append(
            Carga(
                nome=_required_string(item, "name"),
                tipo=TipoCarga(_required_string(item, "type")),
                potencia_va=PotenciaVA(_required_decimal(item, "unit_power_va")),
                quantidade=_required_integer(item, "quantity"),
                tensao_v=(
                    TensaoV(_decimal_from_object(voltage, f"loads[{index}].voltage_v"))
                    if voltage is not None
                    else None
                ),
            )
        )
    return loads


def _assert_ledger_expectation(
    reference_case: ReferenceCase,
    observed: ObservedReferenceCase,
    expectation: LedgerExpectation,
) -> None:
    assert (
        expectation.ledger in observed.ledgers
    ), f"{reference_case.case_id}: ledger ausente: {expectation.ledger}"
    ledger = observed.ledgers[expectation.ledger]
    matching_steps = [
        step
        for step in ledger.passos
        if step.formula is not None
        and step.formula.expressao == expectation.formula
        and any(
            rule.codigo == expectation.rule_code
            and rule.fonte == expectation.rule_source
            for rule in step.regras_aplicadas
        )
    ]
    assert len(matching_steps) == 1, (
        f"{reference_case.case_id}: ledger={expectation.ledger}; "
        f"formula={expectation.formula}; rule_code={expectation.rule_code}; "
        f"correspondencias={len(matching_steps)}"
    )
    step = matching_steps[0]
    assert step.resultado is not None, f"{reference_case.case_id}: resultado ausente"
    assert step.resultado.valor == Decimal(expectation.result), reference_case.case_id
    assert any(
        rule.codigo == expectation.rule_code and rule.fonte == expectation.rule_source
        for rule in step.regras_aplicadas
    ), f"{reference_case.case_id}: referencia de Ledger divergente"
    assert step.justificativa_tecnica, reference_case.case_id

    observed_inputs = {item.nome: str(item.valor) for item in step.entradas}
    for name, expected in expectation.input_values.items():
        assert (
            observed_inputs.get(name) == expected
        ), f"{reference_case.case_id}: entrada de Ledger divergente: {name}"


def _required_power_value(value: PotenciaVA | None) -> Decimal:
    assert value is not None
    return value.valor


def _required_mapping(mapping: dict[str, object], key: str) -> dict[str, object]:
    return _raw_mapping(mapping[key])


def _required_list(mapping: dict[str, object], key: str) -> list[object]:
    value = mapping[key]
    assert isinstance(value, list)
    return cast(list[object], value)


def _required_string(mapping: dict[str, object], key: str) -> str:
    value = mapping[key]
    assert isinstance(value, str)
    return value


def _required_integer(mapping: dict[str, object], key: str) -> int:
    value = mapping[key]
    assert isinstance(value, int) and not isinstance(value, bool)
    return value


def _required_decimal(mapping: dict[str, object], key: str) -> Decimal:
    return _decimal_from_object(mapping[key], key)


def _decimal_from_object(value: object, context: str) -> Decimal:
    assert isinstance(value, str | int)
    return Decimal(str(value))


def _raw_cases(document: dict[str, object]) -> list[object]:
    return _required_list(document, "cases")


def _first_raw_case(document: dict[str, object]) -> dict[str, object]:
    return _raw_mapping(_raw_cases(document)[0])


def _raw_mapping(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    assert all(isinstance(key, str) for key in value)
    return cast(dict[str, object], value)
