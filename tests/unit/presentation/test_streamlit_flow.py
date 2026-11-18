"""Tests for Streamlit MVP orchestration helpers."""

from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest

import eletrocopilot.presentation.streamlit.flow as flow_module
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
)
from eletrocopilot.presentation.streamlit import (
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitResultState,
    StreamlitSupplySystemInput,
    StreamlitValidationIssue,
    add_streamlit_environment,
    add_streamlit_load,
    build_project_dto,
    build_streamlit_input_signature,
    build_streamlit_project_summary,
    can_display_streamlit_outputs,
    count_streamlit_specific_loads,
    determine_streamlit_result_state,
    execute_streamlit_mvp_flow,
    format_streamlit_current_a,
    format_streamlit_issue,
    format_streamlit_label,
    format_streamlit_power_va,
    format_streamlit_reason,
    recommend_streamlit_next_step,
    remove_streamlit_environment,
    remove_streamlit_load,
    replace_streamlit_environment,
    replace_streamlit_load,
    summarize_streamlit_loads,
    validate_streamlit_environment_input,
    validate_streamlit_load_input,
    validate_streamlit_project_input,
    validate_streamlit_supply_system_input,
)
from eletrocopilot.presentation.streamlit.project_limits import (
    MAX_JSON_ENVIRONMENTS,
    MAX_JSON_LOADS_PER_ENVIRONMENT,
    MAX_JSON_TOTAL_LOADS,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_SOURCE_FILES = (
    PROJECT_ROOT / "streamlit_app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "demo.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "flow.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "charts.py",
    PROJECT_ROOT
    / "src"
    / "eletrocopilot"
    / "presentation"
    / "streamlit"
    / "csv_export.py",
    PROJECT_ROOT
    / "src"
    / "eletrocopilot"
    / "presentation"
    / "streamlit"
    / "json_local.py",
    PROJECT_ROOT
    / "src"
    / "eletrocopilot"
    / "presentation"
    / "streamlit"
    / "review_presenter.py",
    PROJECT_ROOT
    / "src"
    / "eletrocopilot"
    / "presentation"
    / "streamlit"
    / "governance_presenter.py",
)
STREAMLIT_CONFIG = PROJECT_ROOT / ".streamlit" / "config.toml"


def _sample_input() -> StreamlitProjectInput:
    return StreamlitProjectInput(
        nome="Casa Streamlit",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )


def test_build_project_dto_from_streamlit_input() -> None:
    dto = build_project_dto(_sample_input())

    assert dto.nome == "Casa Streamlit"
    assert dto.tensao_padrao_v == Decimal("127")
    assert len(dto.ambientes) == 2
    assert dto.ambientes[1].cargas[0].nome == "Forno eletrico"
    assert dto.ambientes[1].cargas[0].tipo == TipoCarga.TUE


def test_build_project_dto_preserves_multiple_specific_loads() -> None:
    flow_input = StreamlitProjectInput(
        nome="Casa com cargas",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno elétrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    StreamlitLoadInput(
                        nome="Cooktop",
                        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
                        potencia_va=Decimal("4400"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )

    dto = build_project_dto(flow_input)

    assert len(dto.ambientes[0].cargas) == 2
    assert dto.ambientes[0].cargas[1].nome == "Cooktop"


def test_validate_streamlit_project_input_rejects_invalid_project() -> None:
    invalid_input = StreamlitProjectInput(
        nome=" ",
        tensao_padrao_v=Decimal("0"),
        ambientes=(),
    )

    issues = validate_streamlit_project_input(invalid_input)

    assert {issue.campo for issue in issues} == {
        "projeto.nome",
        "projeto.tensao_padrao_v",
        "projeto.ambientes",
    }
    assert any("nome do projeto" in issue.mensagem for issue in issues)


def test_validate_streamlit_environment_input_rejects_invalid_environment() -> None:
    invalid_environment = StreamlitEnvironmentInput(
        nome="",
        tipo=TipoAmbiente.SALA,
        area_m2=Decimal("0"),
        perimetro_m=Decimal("-1"),
    )

    issues = validate_streamlit_environment_input(invalid_environment)

    assert {issue.campo for issue in issues} == {
        "ambiente.nome",
        "ambiente.area_m2",
        "ambiente.perimetro_m",
    }
    assert any("área maior que zero" in issue.mensagem for issue in issues)


def test_validate_streamlit_load_input_rejects_invalid_load() -> None:
    invalid_load = StreamlitLoadInput(
        nome=" ",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("0"),
        quantidade=0,
        tensao_v=Decimal("-220"),
    )

    issues = validate_streamlit_load_input(invalid_load)

    assert {issue.campo for issue in issues} == {
        "carga.nome",
        "carga.potencia_va",
        "carga.quantidade",
        "carga.tensao_v",
    }
    assert any("tensão da carga" in issue.mensagem for issue in issues)


def test_build_project_dto_raises_structured_error_for_invalid_input() -> None:
    invalid_input = StreamlitProjectInput(
        nome="Casa invalida",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
        ),
    )

    try:
        build_project_dto(invalid_input)
    except StreamlitInputValidationError as exc:
        assert exc.issues[0].campo == "ambientes[0].nome"
        assert "ambientes[0].nome" in str(exc)
    else:
        raise AssertionError("Entrada invalida deveria gerar erro estruturado.")


def test_validate_streamlit_project_input_accepts_valid_flow_input() -> None:
    assert validate_streamlit_project_input(_sample_input()) == ()


def test_flow_rejects_unsafe_decimal_before_dto_or_engineering() -> None:
    base = _sample_input()
    unsafe = StreamlitProjectInput(
        nome=base.nome,
        tensao_padrao_v=Decimal("1e308"),
        ambientes=base.ambientes,
        criterios_condutor=base.criterios_condutor,
    )

    issues = validate_streamlit_project_input(unsafe)
    signature = build_streamlit_input_signature(unsafe)

    assert issues == (
        StreamlitValidationIssue(
            "projeto.tensao_padrao_v",
            "Informe um valor dentro da faixa computacional segura.",
        ),
    )
    assert signature.tensao_padrao_v.startswith("unsafe:")
    assert len(signature.tensao_padrao_v) < 80


def test_flow_rejects_temperature_outside_shared_interval() -> None:
    base = _sample_input()
    invalid_temperature = StreamlitConductorCriteriaInput(
        material=base.criterios_condutor.material,
        tipo_isolacao=base.criterios_condutor.tipo_isolacao,
        metodo_instalacao=base.criterios_condutor.metodo_instalacao,
        numero_condutores_carregados=(
            base.criterios_condutor.numero_condutores_carregados
        ),
        tipo_instalacao=base.criterios_condutor.tipo_instalacao,
        temperatura_ambiente_c=Decimal("100.1"),
    )
    project = StreamlitProjectInput(
        nome=base.nome,
        tensao_padrao_v=base.tensao_padrao_v,
        ambientes=base.ambientes,
        criterios_condutor=invalid_temperature,
    )

    issues = validate_streamlit_project_input(project)

    assert issues == (
        StreamlitValidationIssue(
            "condutor.temperatura_ambiente_c",
            "Informe temperatura entre -50 e 100 graus Celsius.",
        ),
    )


def test_flow_rejects_boolean_quantity_without_treating_it_as_integer() -> None:
    issues = validate_streamlit_load_input(
        StreamlitLoadInput(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("100"),
            quantidade=True,
        )
    )

    assert issues == (
        StreamlitValidationIssue(
            "carga.quantidade",
            "Informe quantidade maior que zero.",
        ),
    )


@pytest.mark.parametrize("quantity", [1, MAX_LOAD_QUANTITY - 1, MAX_LOAD_QUANTITY])
def test_flow_accepts_operational_load_quantity_interval(quantity: int) -> None:
    issues = validate_streamlit_load_input(
        StreamlitLoadInput(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("100"),
            quantidade=quantity,
        )
    )

    assert issues == ()


@pytest.mark.parametrize(
    "quantity",
    [
        MAX_LOAD_QUANTITY + 1,
        10**12,
        10**28,
        int("9" * 1000),
        True,
        False,
        0,
        -1,
        1.0,
        "1",
    ],
)
def test_flow_rejects_load_quantity_outside_operational_policy(
    quantity: object,
) -> None:
    issues = validate_streamlit_load_input(
        StreamlitLoadInput(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("100"),
            quantidade=quantity,  # type: ignore[arg-type]
        )
    )

    assert len(issues) == 1
    assert issues[0].campo == "carga.quantidade"


def test_execute_rejects_quantity_above_limit_before_dto_or_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    base = _sample_input()
    environment = base.ambientes[1]
    invalid_input = replace(
        base,
        ambientes=(
            base.ambientes[0],
            replace(
                environment,
                cargas=(
                    replace(
                        environment.cargas[0],
                        quantidade=MAX_LOAD_QUANTITY + 1,
                    ),
                ),
            ),
        ),
    )

    def fail_if_dto_is_built(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("DTO or engineering pipeline must not be reached")

    monkeypatch.setattr(flow_module, "build_project_dto", fail_if_dto_is_built)

    with pytest.raises(StreamlitInputValidationError, match="quantidade"):
        execute_streamlit_mvp_flow(invalid_input)


def test_build_streamlit_input_signature_is_deterministic_for_equivalent_decimals() -> (
    None
):
    base = _sample_input()
    equivalent = StreamlitProjectInput(
        nome=base.nome,
        tensao_padrao_v=Decimal("127.00"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12.0"),
                perimetro_m=Decimal("14.00"),
            ),
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9.00"),
                perimetro_m=Decimal("12.0"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200.00"),
                        quantidade=1,
                        tensao_v=Decimal("220.0"),
                    ),
                ),
            ),
        ),
    )

    assert build_streamlit_input_signature(base) == build_streamlit_input_signature(
        equivalent
    )


def test_unsafe_decimal_signature_uses_deterministic_distinct_digests() -> None:
    base = _sample_input()

    def with_unsafe_power(value: str) -> StreamlitProjectInput:
        kitchen = base.ambientes[1]
        load = kitchen.cargas[0]
        return StreamlitProjectInput(
            nome=base.nome,
            tensao_padrao_v=base.tensao_padrao_v,
            ambientes=(
                base.ambientes[0],
                StreamlitEnvironmentInput(
                    nome=kitchen.nome,
                    tipo=kitchen.tipo,
                    area_m2=kitchen.area_m2,
                    perimetro_m=kitchen.perimetro_m,
                    cargas=(
                        StreamlitLoadInput(
                            nome=load.nome,
                            tipo=load.tipo,
                            potencia_va=Decimal(value),
                            quantidade=load.quantidade,
                            tensao_v=load.tensao_v,
                        ),
                    ),
                ),
            ),
        )

    first = with_unsafe_power("12345678901234561000000000000")
    second = with_unsafe_power("12345678901234562000000000000")
    first_signature = build_streamlit_input_signature(first)
    repeated_signature = build_streamlit_input_signature(first)
    second_signature = build_streamlit_input_signature(second)
    first_marker = first_signature.ambientes[1].cargas[0].potencia_va
    second_marker = second_signature.ambientes[1].cargas[0].potencia_va

    assert first_marker.startswith("unsafe:sha256:")
    assert len(first_marker) == len("unsafe:sha256:") + 64
    assert first_signature == repeated_signature
    assert first_marker != second_marker
    assert not first_signature.is_valid
    assert not second_signature.is_valid


def test_unsafe_input_signature_never_marks_results_as_current() -> None:
    valid_input = _sample_input()
    result = execute_streamlit_mvp_flow(valid_input)
    unsafe_input = StreamlitProjectInput(
        nome=valid_input.nome,
        tensao_padrao_v=Decimal("1e308"),
        ambientes=valid_input.ambientes,
    )
    unsafe_signature = build_streamlit_input_signature(unsafe_input)

    assert (
        determine_streamlit_result_state(
            result=result,
            current_signature=unsafe_signature,
            generated_signature=unsafe_signature,
        )
        == StreamlitResultState.DESATUALIZADOS
    )


def test_build_streamlit_input_signature_changes_when_inputs_change() -> None:
    base = _sample_input()
    base_signature = build_streamlit_input_signature(base)
    changed_criteria = StreamlitConductorCriteriaInput(
        material=MaterialCondutor.ALUMINIO,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )
    changed_projects = (
        StreamlitProjectInput(
            nome="Outro projeto",
            tensao_padrao_v=base.tensao_padrao_v,
            ambientes=base.ambientes,
        ),
        StreamlitProjectInput(
            nome=base.nome,
            tensao_padrao_v=Decimal("220"),
            ambientes=base.ambientes,
        ),
        StreamlitProjectInput(
            nome=base.nome,
            tensao_padrao_v=base.tensao_padrao_v,
            ambientes=(
                StreamlitEnvironmentInput(
                    nome="Sala alterada",
                    tipo=TipoAmbiente.SALA,
                    area_m2=Decimal("12"),
                    perimetro_m=Decimal("14"),
                ),
                base.ambientes[1],
            ),
        ),
        StreamlitProjectInput(
            nome=base.nome,
            tensao_padrao_v=base.tensao_padrao_v,
            ambientes=(
                base.ambientes[0],
                StreamlitEnvironmentInput(
                    nome="Cozinha",
                    tipo=TipoAmbiente.COZINHA,
                    area_m2=Decimal("9"),
                    perimetro_m=Decimal("12"),
                    cargas=(
                        StreamlitLoadInput(
                            nome="Forno eletrico",
                            tipo=TipoCarga.TUE,
                            potencia_va=Decimal("2500"),
                            quantidade=1,
                            tensao_v=Decimal("220"),
                        ),
                    ),
                ),
            ),
        ),
        StreamlitProjectInput(
            nome=base.nome,
            tensao_padrao_v=base.tensao_padrao_v,
            ambientes=base.ambientes,
            criterios_condutor=changed_criteria,
        ),
    )

    assert all(
        build_streamlit_input_signature(project) != base_signature
        for project in changed_projects
    )


def test_streamlit_result_state_and_summary_follow_input_signature() -> None:
    project_input = _sample_input()
    signature = build_streamlit_input_signature(project_input)
    result = execute_streamlit_mvp_flow(
        project_input,
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )
    changed_signature = build_streamlit_input_signature(
        StreamlitProjectInput(
            nome=project_input.nome,
            tensao_padrao_v=Decimal("220"),
            ambientes=project_input.ambientes,
        )
    )

    assert (
        determine_streamlit_result_state(
            result=None,
            current_signature=signature,
            generated_signature=None,
        )
        == StreamlitResultState.NAO_GERADOS
    )
    assert (
        determine_streamlit_result_state(
            result=result,
            current_signature=signature,
            generated_signature=signature,
        )
        == StreamlitResultState.ATUALIZADOS
    )
    assert (
        determine_streamlit_result_state(
            result=result,
            current_signature=changed_signature,
            generated_signature=signature,
        )
        == StreamlitResultState.DESATUALIZADOS
    )
    assert can_display_streamlit_outputs(StreamlitResultState.ATUALIZADOS)
    assert not can_display_streamlit_outputs(StreamlitResultState.DESATUALIZADOS)

    summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=signature,
    )

    assert summary.quantidade_ambientes == 2
    assert summary.quantidade_cargas_especificas == 1
    assert summary.estado_resultados == StreamlitResultState.ATUALIZADOS


def test_streamlit_next_step_messages_cover_result_states() -> None:
    assert (
        recommend_streamlit_next_step(
            quantidade_ambientes=0,
            estado_resultados=StreamlitResultState.NAO_GERADOS,
        )
        == "Comece cadastrando o primeiro ambiente."
    )
    assert (
        recommend_streamlit_next_step(
            quantidade_ambientes=1,
            estado_resultados=StreamlitResultState.NAO_GERADOS,
        )
        == "Revise os ambientes e cargas e gere os resultados."
    )
    assert (
        recommend_streamlit_next_step(
            quantidade_ambientes=1,
            estado_resultados=StreamlitResultState.ATUALIZADOS,
        )
        == "Os resultados correspondem aos dados atuais do projeto."
    )
    assert (
        recommend_streamlit_next_step(
            quantidade_ambientes=1,
            estado_resultados=StreamlitResultState.DESATUALIZADOS,
        )
        == "Os dados foram alterados. Gere os resultados novamente."
    )


def test_count_streamlit_specific_loads_uses_real_environment_list() -> None:
    assert count_streamlit_specific_loads(_sample_input().ambientes) == 1
    assert count_streamlit_specific_loads(()) == 0


def test_add_streamlit_environment_appends_valid_environment() -> None:
    environments = _sample_input().ambientes[:1]
    bedroom = StreamlitEnvironmentInput(
        nome="Quarto",
        tipo=TipoAmbiente.DORMITORIO,
        area_m2=Decimal("10"),
        perimetro_m=Decimal("12"),
    )

    updated = add_streamlit_environment(environments, bedroom)

    assert len(updated) == 2
    assert updated[0].nome == "Sala"
    assert updated[1].nome == "Quarto"


def test_add_streamlit_environment_rejects_limit_plus_one_before_mutation() -> None:
    environment = _sample_input().ambientes[0]
    environments = (environment,) * MAX_JSON_ENVIRONMENTS
    candidate = replace(environment, nome="Ambiente novo")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        add_streamlit_environment(environments, candidate)

    assert exc_info.value.issues[0].campo == "projeto.ambientes"
    assert len(environments) == MAX_JSON_ENVIRONMENTS


def test_add_streamlit_environment_accepts_exact_limit() -> None:
    environment = _sample_input().ambientes[0]
    environments = (environment,) * (MAX_JSON_ENVIRONMENTS - 1)

    updated = add_streamlit_environment(
        environments,
        replace(environment, nome="Ambiente final"),
    )

    assert len(updated) == MAX_JSON_ENVIRONMENTS


def test_add_streamlit_load_appends_one_specific_load_to_existing_environment() -> None:
    environments = _sample_input().ambientes[:1]
    load = StreamlitLoadInput(
        nome="Chuveiro",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("5500"),
        quantidade=1,
        tensao_v=Decimal("220"),
    )

    updated = add_streamlit_load(environments, 0, load)

    assert len(updated) == 1
    assert len(updated[0].cargas) == 1
    assert updated[0].cargas[0].nome == "Chuveiro"


def test_add_streamlit_load_rejects_per_environment_limit_plus_one() -> None:
    environment = _sample_input().ambientes[0]
    load = StreamlitLoadInput(
        nome="Carga",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("100"),
    )
    environments = (
        replace(
            environment,
            cargas=(load,) * MAX_JSON_LOADS_PER_ENVIRONMENT,
        ),
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        add_streamlit_load(environments, 0, load)

    assert exc_info.value.issues[0].campo == "ambientes[0].cargas"
    assert len(environments[0].cargas) == MAX_JSON_LOADS_PER_ENVIRONMENT


def test_add_streamlit_load_rejects_total_limit_plus_one() -> None:
    environment = _sample_input().ambientes[0]
    load = StreamlitLoadInput(
        nome="Carga",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("100"),
    )
    full_environments = tuple(
        replace(
            environment,
            nome=f"Ambiente {index}",
            cargas=(load,) * MAX_JSON_LOADS_PER_ENVIRONMENT,
        )
        for index in range(MAX_JSON_TOTAL_LOADS // MAX_JSON_LOADS_PER_ENVIRONMENT)
    )
    environments = (*full_environments, replace(environment, nome="Vazio"))

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        add_streamlit_load(environments, len(environments) - 1, load)

    assert exc_info.value.issues[0].campo == "projeto.cargas"
    assert sum(len(item.cargas) for item in environments) == MAX_JSON_TOTAL_LOADS


def test_add_streamlit_load_accepts_exact_per_environment_and_total_limits() -> None:
    environment = _sample_input().ambientes[0]
    load = StreamlitLoadInput(
        nome="Carga",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("100"),
    )
    full_environments = tuple(
        replace(
            environment,
            nome=f"Ambiente {index}",
            cargas=(load,) * MAX_JSON_LOADS_PER_ENVIRONMENT,
        )
        for index in range((MAX_JSON_TOTAL_LOADS // MAX_JSON_LOADS_PER_ENVIRONMENT) - 1)
    )
    last_environment = replace(
        environment,
        nome="Final",
        cargas=(load,) * (MAX_JSON_LOADS_PER_ENVIRONMENT - 1),
    )
    environments = (*full_environments, last_environment)

    updated = add_streamlit_load(environments, len(environments) - 1, load)

    assert len(updated[-1].cargas) == MAX_JSON_LOADS_PER_ENVIRONMENT
    assert sum(len(item.cargas) for item in updated) == MAX_JSON_TOTAL_LOADS


def test_add_streamlit_load_appends_multiple_loads_without_new_environment() -> None:
    environments = _sample_input().ambientes[:1]
    loads = (
        StreamlitLoadInput(
            nome="Chuveiro",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("5500"),
            tensao_v=Decimal("220"),
        ),
        StreamlitLoadInput(
            nome="Forno",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("2200"),
            tensao_v=Decimal("220"),
        ),
        StreamlitLoadInput(
            nome="Secadora",
            tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
            potencia_va=Decimal("1800"),
            tensao_v=Decimal("127"),
        ),
    )

    updated = environments
    for load in loads:
        updated = add_streamlit_load(updated, 0, load)

    assert len(updated) == 1
    assert [load.nome for load in updated[0].cargas] == [
        "Chuveiro",
        "Forno",
        "Secadora",
    ]
    assert summarize_streamlit_loads(updated[0].cargas) == (
        "3 cargas específicas: Chuveiro, Forno, Secadora"
    )


def test_add_streamlit_load_rejects_invalid_index_and_invalid_load() -> None:
    environments = _sample_input().ambientes[:1]
    valid_load = StreamlitLoadInput(
        nome="Chuveiro",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("5500"),
    )
    invalid_load = StreamlitLoadInput(
        nome="",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("0"),
        quantidade=0,
    )

    try:
        add_streamlit_load(environments, 99, valid_load)
    except StreamlitInputValidationError as exc:
        assert exc.issues[0].campo == "ambiente.indice"
    else:
        raise AssertionError("Indice invalido deveria gerar erro estruturado.")

    try:
        add_streamlit_load(environments, 0, invalid_load)
    except StreamlitInputValidationError as exc:
        assert {issue.campo for issue in exc.issues} >= {
            "carga.nome",
            "carga.potencia_va",
            "carga.quantidade",
        }
    else:
        raise AssertionError("Carga invalida deveria gerar erro estruturado.")


def test_remove_streamlit_environment_removes_specific_environment_and_loads() -> None:
    environments = _sample_input().ambientes

    updated = remove_streamlit_environment(environments, 1)

    assert len(updated) == 1
    assert updated[0].nome == "Sala"
    assert all(load.nome != "Forno eletrico" for load in updated[0].cargas)


def test_replace_streamlit_environment_updates_without_duplicating() -> None:
    environments = _sample_input().ambientes
    updated_environment = StreamlitEnvironmentInput(
        nome="Sala integrada",
        tipo=TipoAmbiente.SALA,
        area_m2=Decimal("15"),
        perimetro_m=Decimal("18"),
        cargas=environments[0].cargas,
    )

    updated = replace_streamlit_environment(environments, 0, updated_environment)

    assert len(updated) == len(environments)
    assert updated[0].nome == "Sala integrada"
    assert updated[0].area_m2 == Decimal("15")
    assert updated[1].nome == "Cozinha"


def test_replace_streamlit_load_updates_specific_load() -> None:
    environments = _sample_input().ambientes
    updated_load = StreamlitLoadInput(
        nome="Forno ajustado",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("2500"),
        quantidade=2,
        tensao_v=Decimal("220"),
    )

    updated = replace_streamlit_load(environments, 1, 0, updated_load)

    assert updated[1].cargas[0].nome == "Forno ajustado"
    assert updated[1].cargas[0].potencia_va == Decimal("2500")
    assert updated[1].cargas[0].quantidade == 2
    assert len(updated) == len(environments)


def test_remove_streamlit_load_keeps_environment_and_other_loads() -> None:
    environments = (
        StreamlitEnvironmentInput(
            nome="Cozinha",
            tipo=TipoAmbiente.COZINHA,
            area_m2=Decimal("9"),
            perimetro_m=Decimal("12"),
            cargas=(
                StreamlitLoadInput(
                    nome="Forno",
                    tipo=TipoCarga.TUE,
                    potencia_va=Decimal("2200"),
                ),
                StreamlitLoadInput(
                    nome="Cooktop",
                    tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
                    potencia_va=Decimal("4400"),
                ),
            ),
        ),
    )

    updated = remove_streamlit_load(environments, 0, 0)

    assert len(updated) == 1
    assert len(updated[0].cargas) == 1
    assert updated[0].cargas[0].nome == "Cooktop"


def test_streamlit_edit_helpers_reject_invalid_indexes_and_data() -> None:
    environments = _sample_input().ambientes

    try:
        remove_streamlit_environment(environments, 99)
    except StreamlitInputValidationError as exc:
        assert exc.issues[0].campo == "ambiente.indice"
    else:
        raise AssertionError("Indice invalido deveria gerar erro estruturado.")

    invalid_load = StreamlitLoadInput(
        nome="",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("0"),
        quantidade=0,
    )
    try:
        replace_streamlit_load(environments, 1, 0, invalid_load)
    except StreamlitInputValidationError as exc:
        assert {issue.campo for issue in exc.issues} >= {
            "carga.nome",
            "carga.potencia_va",
            "carga.quantidade",
        }
    else:
        raise AssertionError("Carga invalida deveria gerar erro estruturado.")


def test_format_streamlit_label_returns_readable_labels() -> None:
    assert format_streamlit_label(TipoAmbiente.SALA) == "Sala"
    assert (
        format_streamlit_label(TipoAmbiente.COZINHA_AREA_SERVICO)
        == "Cozinha-área de serviço"
    )
    assert (
        format_streamlit_label(TipoAmbiente.ANALOGO_COZINHA_SERVICO)
        == "Análogo ao grupo cozinha/serviço"
    )
    assert format_streamlit_label(MaterialCondutor.COBRE) == "Cobre"
    assert format_streamlit_label(TipoIsolacao.PVC) == "PVC"
    assert (
        format_streamlit_label(MetodoInstalacao.ELETRODUTO_EMBUTIDO)
        == "Eletroduto embutido"
    )
    assert format_streamlit_label(TipoInstalacao.INTERNA) == "Interna"
    assert format_streamlit_label(TipoCarga.EQUIPAMENTO_ESPECIFICO) == (
        "Equipamento específico"
    )
    assert (
        format_streamlit_label(ConductorSizingMemorialStatusType.BLOQUEADO)
        == "Pendente"
    )


def test_format_streamlit_issue_hides_internal_field_names() -> None:
    issue = StreamlitValidationIssue(
        campo="ambientes[0].cargas[0].potencia_va",
        mensagem="Informe potência maior que zero.",
    )

    message = format_streamlit_issue(issue)

    assert message == "Potência da carga: Informe potência maior que zero."
    assert "ambientes[0]" not in message
    assert "potencia_va" not in message


def test_format_streamlit_reason_returns_readable_text() -> None:
    assert format_streamlit_reason("ausencia_dados_oficiais_licenciados") == (
        "Ausência de dados oficiais/licenciados parametrizados"
    )


def test_format_streamlit_numbers_for_visual_output() -> None:
    assert format_streamlit_current_a(Decimal("6.299212598425196850393700787")) == (
        "6,30 A"
    )
    assert format_streamlit_power_va(Decimal("2200")) == "2.200 VA"


def test_summarize_streamlit_loads_counts_multiple_loads() -> None:
    loads = (
        StreamlitLoadInput(
            nome="Forno",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("2200"),
        ),
        StreamlitLoadInput(
            nome="Cooktop",
            tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
            potencia_va=Decimal("4400"),
        ),
    )

    assert summarize_streamlit_loads(loads) == "2 cargas específicas: Forno, Cooktop"


def test_execute_streamlit_mvp_flow_uses_existing_pipeline() -> None:
    result = execute_streamlit_mvp_flow(
        _sample_input(),
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert result.projeto.nome == "Casa Streamlit"
    assert result.previsao_carga.potencia_total.valor > 0
    assert {circuito.identificacao for circuito in result.divisao_circuitos.circuitos}
    assert all(
        corrente.corrente.valor > 0 for corrente in result.correntes_circuitos.circuitos
    )
    assert all(
        status.status.value == "bloqueado"
        for status in result.status_dimensionamento_condutores
    )
    assert result.governance_gate.status == "requer_revisao_humana"
    assert result.governance_gate.bloqueadas == 0
    assert result.governance_gate.pendentes >= 1
    assert "# Memorial descritivo e de cálculo preliminar" in result.memorial_markdown
    assert (
        "# Levantamento preliminar de pontos, cargas e circuitos"
        in result.lista_materiais_markdown
    )
    assert (
        "# Relatório preliminar do projeto elétrico"
        in result.relatorio_consolidado_markdown
    )


def test_execute_streamlit_flow_after_environment_edit() -> None:
    environments = replace_streamlit_environment(
        _sample_input().ambientes,
        0,
        StreamlitEnvironmentInput(
            nome="Sala editada",
            tipo=TipoAmbiente.SALA,
            area_m2=Decimal("13"),
            perimetro_m=Decimal("15"),
        ),
    )
    project_input = StreamlitProjectInput(
        nome="Casa editada",
        tensao_padrao_v=Decimal("127"),
        ambientes=environments,
    )

    result = execute_streamlit_mvp_flow(
        project_input,
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert result.projeto.nome == "Casa editada"
    assert any(
        item.ambiente.nome == "Sala editada" for item in result.previsao_carga.ambientes
    )


def test_execute_streamlit_flow_after_environment_removal() -> None:
    environments = remove_streamlit_environment(_sample_input().ambientes, 1)
    project_input = StreamlitProjectInput(
        nome="Casa reduzida",
        tensao_padrao_v=Decimal("127"),
        ambientes=environments,
    )

    result = execute_streamlit_mvp_flow(
        project_input,
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert len(result.previsao_carga.ambientes) == 1
    assert result.previsao_carga.ambientes[0].ambiente.nome == "Sala"


def test_streamlit_layer_does_not_duplicate_normative_formulas() -> None:
    source = _read_streamlit_sources()
    forbidden_formula_fragments = (
        "P_tug =",
        "Q_tug =",
        "P_iluminacao =",
        "P_circuito =",
        "I = S / U",
        "selecionar menor secao",
    )

    assert all(fragment not in source for fragment in forbidden_formula_fragments)


def test_streamlit_interface_uses_friendly_action_text() -> None:
    source = _read_streamlit_sources()

    assert "Gerar resultados do projeto" in source
    assert "Carregar exemplo residencial" in source
    assert "Adicionar carga específica/TUE a ambiente existente" in source
    assert "Quantidade de cargas específicas neste ambiente" not in source
    assert "Adicionar TUE/carga específica" not in source
    assert "Editar ambiente selecionado" in source
    assert "Remover ambiente selecionado" in source
    assert "Editar carga selecionada" in source
    assert "Remover carga selecionada" in source
    assert "Modo edição ativo - Ambiente:" in source
    assert "Modo edição ativo - Carga específica/TUE:" in source
    assert "Salvar alterações" in source
    assert "Cancelar edição" in source
    assert "Salvar carga" not in source
    assert "Cancelar edição da carga" not in source
    assert "Executar fluxo deterministico" not in source


def test_streamlit_interface_uses_current_dataframe_width_api() -> None:
    source = _read_streamlit_sources()

    assert 'width="stretch"' in source
    assert "use_container_width" not in source


def test_streamlit_toolbar_uses_minimal_mode() -> None:
    config = STREAMLIT_CONFIG.read_text(encoding="utf-8")

    assert 'toolbarMode = "minimal"' in config


def test_streamlit_layer_has_no_ai_database_or_pdf_dependency() -> None:
    source = _read_streamlit_sources().lower()
    forbidden_fragments = (
        "openai",
        "chatcompletion",
        "sqlalchemy",
        "sqlite",
        "reportlab",
        "gerar_pdf",
        "render_pdf",
        "login",
        "auth",
        "dimensionar_disjuntor",
        # JSON input names are allowed; electrical calculation calls stay forbidden.
        "calcular_queda",
        "marketplace",
        "fornecedor",
        "orcamento",
        "planta_visual",
        "pontos_editaveis",
    )

    assert all(fragment not in source for fragment in forbidden_fragments)


def _read_streamlit_sources() -> str:
    return "\n".join(
        path.read_text(encoding="utf-8") for path in STREAMLIT_SOURCE_FILES
    )


def _supply_input(
    *,
    phase_phase_voltage: str = "220",
    reversed_phases: bool = False,
) -> StreamlitSupplySystemInput:
    phases: tuple[FaseAlimentacao, ...] = (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    if reversed_phases:
        phases = tuple(reversed(phases))

    return StreamlitSupplySystemInput(
        fases_disponiveis=phases,
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=Decimal(phase_phase_voltage),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def test_build_project_dto_maps_supply_system() -> None:
    data = replace(
        _sample_input(),
        sistema_alimentacao=_supply_input(reversed_phases=True),
    )

    dto = build_project_dto(data)

    assert dto.sistema_alimentacao is not None
    assert dto.sistema_alimentacao.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )


def test_supply_system_validation_rejects_missing_phase_phase_voltage() -> None:
    invalid = StreamlitSupplySystemInput(
        fases_disponiveis=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=None,
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    issues = validate_streamlit_supply_system_input(invalid)

    assert {issue.campo for issue in issues} == {
        "projeto.sistema_alimentacao.tensao_fase_fase_v",
    }


def test_supply_signature_uses_canonical_phase_order() -> None:
    first = replace(_sample_input(), sistema_alimentacao=_supply_input())
    reversed_order = replace(
        _sample_input(),
        sistema_alimentacao=_supply_input(reversed_phases=True),
    )
    changed_voltage = replace(
        _sample_input(),
        sistema_alimentacao=_supply_input(phase_phase_voltage="230"),
    )

    assert build_streamlit_input_signature(first) == (
        build_streamlit_input_signature(reversed_order)
    )
    assert build_streamlit_input_signature(first) != (
        build_streamlit_input_signature(changed_voltage)
    )


def test_flow_preserves_supply_system_without_changing_current_logic() -> None:
    data = replace(_sample_input(), sistema_alimentacao=_supply_input())

    result = execute_streamlit_mvp_flow(data)

    assert result.projeto.sistema_alimentacao is not None
    assert result.projeto.sistema_alimentacao.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert len(result.correntes_circuitos.circuitos) == len(
        result.divisao_circuitos.circuitos
    )


def test_project_validation_rejects_default_voltage_outside_supply() -> None:
    data = replace(
        _sample_input(),
        tensao_padrao_v=Decimal("380"),
        sistema_alimentacao=_supply_input(),
    )

    issues = validate_streamlit_project_input(data)

    assert {issue.campo for issue in issues} == {
        "projeto.tensao_padrao_v",
    }
    assert "tensões disponíveis" in issues[0].mensagem
