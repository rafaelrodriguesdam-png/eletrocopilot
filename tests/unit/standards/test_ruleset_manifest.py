"""Tests for the effective residential ruleset materialization."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import cast

from eletrocopilot.domain.entities import (
    Ambiente,
    Carga,
    Projeto,
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
)
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.domain.value_objects import (
    AreaM2,
    PerimetroM,
    PotenciaVA,
    TensaoV,
)
from eletrocopilot.engineering.provenance import (
    CURRENT_ENGINE_PROVENANCE,
    RulesetStatus,
    canonical_sha256,
)
from eletrocopilot.engineering.provenance.residential import (
    build_residential_project_technical_inputs,
    create_residential_project_fingerprint,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitEnvironmentInput,
    StreamlitProjectInput,
)
from eletrocopilot.presentation.streamlit.json_local import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    export_streamlit_project_to_json,
)
from eletrocopilot.standards.nbr5410 import ruleset_manifest as ruleset_module
from eletrocopilot.standards.nbr5410.residential import (
    LIGHTING_MINIMUM_POWER_POLICY,
    RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
    TUG_POWER_POLICY,
    TUG_QUANTITY_POLICY,
)
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_CONTENT_HASH,
    RESIDENTIAL_RULESET_MANIFEST,
    build_residential_ruleset_payload,
)

EXPECTED_RESIDENTIAL_RULESET_CONTENT_HASH = (
    "9f3d16db5ba5ebb334b9f388c3ef3c7041999f37eefd99141916866b99ad6300"
)


def _environment(
    name: str,
    *,
    loads: list[Carga] | None = None,
    description: str | None = None,
) -> Ambiente:
    return Ambiente(
        nome=name,
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("10")),
        perimetro_m=PerimetroM(Decimal("10")),
        cargas=loads or [],
        descricao=description,
    )


def _load(name: str, power: str = "1000") -> Carga:
    return Carga(
        nome=name,
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal(power)),
        quantidade=1,
        tensao_v=TensaoV(Decimal("220")),
    )


def test_manifest_is_draft_and_hashes_only_effective_payload() -> None:
    payload = build_residential_ruleset_payload()

    assert RESIDENTIAL_RULESET_MANIFEST.status is RulesetStatus.DRAFT
    assert RESIDENTIAL_RULESET_MANIFEST.content_hash_algorithm == "sha256"
    assert RESIDENTIAL_RULESET_MANIFEST.content_hash == (
        RESIDENTIAL_RULESET_CONTENT_HASH
    )
    assert canonical_sha256(payload) == RESIDENTIAL_RULESET_CONTENT_HASH
    assert RESIDENTIAL_RULESET_CONTENT_HASH == EXPECTED_RESIDENTIAL_RULESET_CONTENT_HASH
    assert len(RESIDENTIAL_RULESET_CONTENT_HASH) == 64
    assert "content_hash" not in payload
    assert "status" not in payload
    assert not hasattr(ruleset_module, "RESIDENTIAL_RULESET_PAYLOAD")


def test_external_payload_mutation_cannot_diverge_manifest_snapshot() -> None:
    external_payload = build_residential_ruleset_payload()
    lighting = _mapping(external_payload["lighting"])
    parameters = _mapping(lighting["parameters"])

    parameters["base_power_va"] = Decimal("999")
    fresh_payload = build_residential_ruleset_payload()

    assert canonical_sha256(external_payload) != RESIDENTIAL_RULESET_CONTENT_HASH
    assert canonical_sha256(fresh_payload) == RESIDENTIAL_RULESET_CONTENT_HASH
    assert (
        _mapping(_mapping(fresh_payload["lighting"])["parameters"])["base_power_va"]
        == LIGHTING_MINIMUM_POWER_POLICY.base_power.valor
    )


def test_ruleset_parameter_change_alters_content_hash() -> None:
    changed = build_residential_ruleset_payload()
    lighting = _mapping(changed["lighting"])
    parameters = _mapping(lighting["parameters"])
    parameters["base_power_va"] = Decimal("101")

    assert canonical_sha256(changed) != RESIDENTIAL_RULESET_CONTENT_HASH


def test_ruleset_parameters_match_real_policy_objects() -> None:
    payload = build_residential_ruleset_payload()
    lighting = _mapping(payload["lighting"])
    lighting_parameters = _mapping(lighting["parameters"])
    tug = _mapping(payload["tug"])
    tug_quantity = _mapping(tug["quantity"])
    tug_quantity_parameters = _mapping(tug_quantity["parameters"])
    tug_power = _mapping(tug["power"])
    tug_power_parameters = _mapping(tug_power["parameters"])
    circuits = _mapping(payload["circuit_division"])
    circuit_parameters = _mapping(circuits["parameters"])
    numeric_limits = _mapping(payload["operational_numeric_limits"])

    assert lighting_parameters["base_area_m2"] == (
        LIGHTING_MINIMUM_POWER_POLICY.base_area.valor
    )
    assert lighting_parameters["base_power_va"] == (
        LIGHTING_MINIMUM_POWER_POLICY.base_power.valor
    )
    assert tug_quantity_parameters["cooking_service_perimeter_step_m"] == (
        TUG_QUANTITY_POLICY.cooking_service_perimeter_step.valor
    )
    assert tug_quantity_parameters["general_perimeter_types"] == (
        TUG_QUANTITY_POLICY.general_perimeter_types
    )
    assert tug_power_parameters["higher_power_first_points"] == (
        TUG_POWER_POLICY.higher_power_first_points
    )
    assert tug_power_parameters["alternative_total_points_threshold"] == 6
    assert tug_power_parameters["alternative_higher_power_first_points"] == 2
    assert tug_power_parameters["higher_power_types"] == (
        TUG_POWER_POLICY.higher_power_types
    )
    assert circuit_parameters["one_specific_load_per_circuit"] == (
        RESIDENTIAL_CIRCUIT_DIVISION_POLICY.one_specific_load_per_circuit
    )
    assert circuit_parameters["separate_cooking_service_tug"] == (
        RESIDENTIAL_CIRCUIT_DIVISION_POLICY.separate_cooking_service_tug
    )
    assert circuit_parameters["cooking_service_types"] == (
        TUG_QUANTITY_POLICY.cooking_service_types
    )
    assert numeric_limits["maximum_load_quantity"] == MAX_LOAD_QUANTITY


def test_ruleset_excludes_blocked_conductor_policy() -> None:
    payload = build_residential_ruleset_payload()
    scope = _mapping(payload["scope"])
    capabilities = cast(frozenset[str], scope["implemented_capabilities"])

    assert "conductors" not in payload
    assert "conductor_sizing" not in payload
    assert not any("condutor" in capability for capability in capabilities)


def test_apparent_current_payload_records_existing_voltage_resolution() -> None:
    payload = build_residential_ruleset_payload()
    apparent_current = _mapping(payload["apparent_current"])
    resolution = _mapping(apparent_current["voltage_resolution"])
    errors = _mapping(resolution["errors"])

    assert resolution["precedence"] == (
        "circuito",
        "cargas_associadas_unanimes",
        "projeto",
    )
    assert (
        resolution["associated_loads_requirement"]
        == "tensoes_declaradas_devem_ser_unanimes"
    )
    assert errors["unresolved"] == (
        "tensao insuficiente para calcular corrente do circuito {identificacao}."
    )
    assert errors["divergent_associated_loads"] == (
        "circuito possui tensoes declaradas divergentes nas cargas associadas: "
        "{identificacao}."
    )


def test_project_input_extraction_excludes_non_technical_metadata() -> None:
    first = Projeto(
        nome="Projeto A",
        descricao="Descricao A",
        ambientes=[
            _environment(
                "Sala",
                loads=[_load("Aquecedor")],
                description="Ambiente A",
            )
        ],
        tensao_padrao_v=TensaoV(Decimal("220")),
    )
    second = Projeto(
        nome="Projeto B",
        descricao="Descricao B",
        ambientes=[
            _environment(
                "Sala",
                loads=[_load("Aquecedor")],
                description="Ambiente B",
            )
        ],
        tensao_padrao_v=TensaoV(Decimal("220")),
    )

    first_inputs = build_residential_project_technical_inputs(first)
    second_inputs = build_residential_project_technical_inputs(second)
    first_fingerprint = create_residential_project_fingerprint(
        first,
        project_schema_version="1.0",
    )
    second_fingerprint = create_residential_project_fingerprint(
        second,
        project_schema_version="1.0",
    )

    assert first_inputs == second_inputs
    assert first_fingerprint.fingerprint_digest == (
        second_fingerprint.fingerprint_digest
    )
    serialized = str(first_inputs).lower()
    for excluded in (
        "project a",
        "descricao",
        "uuid",
        "timestamp",
        "created",
        "host",
        "path",
    ):
        assert excluded not in serialized


def test_environment_and_load_order_are_technical_in_version_one() -> None:
    load_a = _load("Carga A", "1000")
    load_b = _load("Carga B", "2000")
    first = Projeto(
        nome="Projeto",
        ambientes=[
            _environment("Sala A", loads=[load_a, load_b]),
            _environment("Sala B"),
        ],
        tensao_padrao_v=TensaoV(Decimal("220")),
    )
    second = Projeto(
        nome="Projeto",
        ambientes=[
            _environment("Sala B"),
            _environment(
                "Sala A",
                loads=[_load("Carga A", "1000"), _load("Carga B", "2000")],
            ),
        ],
        tensao_padrao_v=TensaoV(Decimal("220")),
    )
    third = Projeto(
        nome="Projeto",
        ambientes=[
            _environment(
                "Sala A",
                loads=[_load("Carga B", "2000"), _load("Carga A", "1000")],
            ),
            _environment("Sala B"),
        ],
        tensao_padrao_v=TensaoV(Decimal("220")),
    )

    first_digest = create_residential_project_fingerprint(
        first,
        project_schema_version="1.0",
    ).fingerprint_digest
    second_digest = create_residential_project_fingerprint(
        second,
        project_schema_version="1.0",
    ).fingerprint_digest
    third_digest = create_residential_project_fingerprint(
        third,
        project_schema_version="1.0",
    ).fingerprint_digest

    assert first_digest != second_digest
    assert first_digest != third_digest


def test_current_json_export_contract_has_no_provenance_fields() -> None:
    project = StreamlitProjectInput(
        nome="Projeto",
        tensao_padrao_v=Decimal("220"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("10"),
                perimetro_m=Decimal("10"),
                cargas=(),
            ),
        ),
    )

    exported = export_streamlit_project_to_json(project)

    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.3"
    assert '"schema_version": "1.3"' in exported
    assert "fingerprint" not in exported
    assert "ruleset" not in exported
    assert "engine_build" not in exported


def test_central_modules_do_not_depend_on_presentation_or_infrastructure() -> None:
    root = Path(__file__).parents[3] / "src" / "eletrocopilot"
    paths = (
        *(root / "engineering" / "provenance").glob("*.py"),
        root / "standards" / "nbr5410" / "ruleset_manifest.py",
    )

    for path in paths:
        source = path.read_text(encoding="utf-8")
        assert "eletrocopilot.presentation" not in source, path
        assert "eletrocopilot.infrastructure" not in source, path


def test_standards_manifest_does_not_orchestrate_calculation_fingerprints() -> None:
    source = (
        Path(__file__).parents[3]
        / "src"
        / "eletrocopilot"
        / "standards"
        / "nbr5410"
        / "ruleset_manifest.py"
    ).read_text(encoding="utf-8")

    for forbidden in (
        "CURRENT_ENGINE_PROVENANCE",
        "CalculationFingerprint",
        "create_calculation_fingerprint",
        "build_residential_project_technical_inputs",
        "create_residential_project_fingerprint",
    ):
        assert forbidden not in source


def test_fingerprint_changes_with_explicit_parameters() -> None:
    project = Projeto(
        nome="Projeto",
        ambientes=[_environment("Sala")],
        tensao_padrao_v=TensaoV(Decimal("220")),
    )
    original = create_residential_project_fingerprint(
        project,
        project_schema_version="1.0",
    )
    changed = create_residential_project_fingerprint(
        project,
        project_schema_version="1.0",
        explicit_parameters={"scenario": "alternative"},
    )
    changed_engine = replace(
        CURRENT_ENGINE_PROVENANCE,
        engine_build="engineering-core-2",
    )

    assert original.fingerprint_digest != changed.fingerprint_digest
    assert changed_engine.engine_build != original.engine.engine_build


def _mapping(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    return cast(dict[str, object], value)


def _supply(phase_phase_voltage: str) -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_1),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal(phase_phase_voltage)),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def test_supply_system_participates_in_residential_fingerprint() -> None:
    without_supply = Projeto(
        nome="Projeto",
        ambientes=[_environment("Sala")],
        tensao_padrao_v=TensaoV(Decimal("127")),
    )
    first = Projeto(
        nome="Projeto",
        ambientes=[_environment("Sala")],
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=_supply("220"),
    )
    second = Projeto(
        nome="Projeto",
        ambientes=[_environment("Sala")],
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=_supply("230"),
    )

    without_inputs = build_residential_project_technical_inputs(without_supply)
    first_inputs = build_residential_project_technical_inputs(first)

    assert "supply_system" not in without_inputs
    assert first_inputs["supply_system"] == {
        "available_phases": ["fase_1", "fase_2"],
        "neutral_available": True,
        "phase_neutral_voltage_v": Decimal("127"),
        "phase_phase_voltage_v": Decimal("220"),
        "data_origin": "declarada_usuario",
    }

    first_digest = create_residential_project_fingerprint(
        first,
        project_schema_version="1.0",
    ).fingerprint_digest
    second_digest = create_residential_project_fingerprint(
        second,
        project_schema_version="1.0",
    ).fingerprint_digest

    assert first_digest != second_digest
