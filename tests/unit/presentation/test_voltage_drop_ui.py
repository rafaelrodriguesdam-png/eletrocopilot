"""Real form interactions, coherent adaptation and input-change regressions."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import Any, cast
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    add_environment,
    click_button,
    generate_results,
    label_key,
    set_selectbox,
    start_app,
)

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao, MaterialCondutor
from eletrocopilot.domain.value_objects import BitolaCondutorMM2, ComprimentoM
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
)
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.voltage_drop import (
    CircuitVoltageDropState,
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
    VoltageDropStatus,
)
from eletrocopilot.presentation.streamlit.app import (
    _VOLTAGE_DROP_PARAMETERS_STATE_KEY,
)
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitFlowResult,
    execute_streamlit_mvp_flow,
)
from eletrocopilot.presentation.streamlit.json_local import (
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)
from eletrocopilot.presentation.streamlit.voltage_drop_flow import (
    evaluate_streamlit_voltage_drop,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)

D = Decimal
PAGE = "src/eletrocopilot/presentation/streamlit/pages/"


def _settings(flow: StreamlitFlowResult) -> StreamlitVoltageDropParametersInput:
    circuit = flow.divisao_circuitos.circuitos[0]
    return StreamlitVoltageDropParametersInput(
        circuit.identificacao,
        criar_assinatura_composicao_circuito(circuit),
        VoltageDropCableParameters(
            D("2"),
            D("1"),
            MaterialCondutor.COBRE,
            BitolaCondutorMM2(D("10")),
            "Cabo fictício",
            D("70"),
            D("60"),
            "Dois condutores iguais",
            "Fonte sintética",
            "1",
        ),
        D("1"),
        VoltageDropHypothesis.TWO_EQUAL_CONDUCTORS_SINUSOIDAL_END_LOAD,
        "Hipótese fictícia revisada",
    )


def _context() -> tuple[
    StreamlitFlowResult,
    PlanoLigacoesCircuitos,
    StreamlitCircuitLengthInput,
    StreamlitVoltageDropParametersInput,
]:
    flow = execute_streamlit_mvp_flow(build_residential_demo_input())
    settings = _settings(flow)
    supply = flow.projeto.sistema_alimentacao
    assert supply is not None
    plan = criar_plano_ligacoes_circuitos(
        divisao=flow.divisao_circuitos,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                settings.identificacao_circuito,
                LigacaoCircuito(
                    (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), False
                ),
            ),
        ),
    )
    route = StreamlitCircuitLengthInput(
        settings.identificacao_circuito,
        settings.assinatura_composicao,
        ComprimentoM(D("50")),
    )
    return flow, plan, route, settings


def test_adapter_uses_actual_plan_current_and_preserves_historical_outputs() -> None:
    flow, plan, route, settings = _context()
    before = flow.correntes_circuitos
    evaluation = evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
    first = next(
        x for x in evaluation.circuitos if x.identificacao_circuito == "CIR-ILU-01"
    )
    assert first.estado == CircuitVoltageDropState.CALCULADO
    assert first.resultado is not None and first.corrente is not None
    assert first.resultado.entrada.tensao == first.corrente.tensao
    # Reference: R_loop=0.2 ohm; I=S/220, independently from kernel formula.
    assert first.resultado.queda_v == first.corrente.corrente.valor * D("0.2")
    assert first.resultado.estado == VoltageDropStatus.SEM_COMPARACAO
    assert all(
        item.resultado is None
        for item in evaluation.circuitos
        if item.identificacao_circuito != "CIR-ILU-01"
    )
    assert flow.correntes_circuitos is before


@pytest.mark.parametrize(
    "which",
    [
        "missing_route",
        "missing_settings",
        "stale_route",
        "stale_settings",
        "missing_plan",
    ],
)
def test_missing_or_stale_inputs_never_fall_back_to_saved_current(which: str) -> None:
    flow, plan, route, settings = _context()
    routes = (
        ()
        if which == "missing_route"
        else (
            (
                replace(route, assinatura_composicao="a" * 64)
                if which == "stale_route"
                else route
            ),
        )
    )
    parameters = (
        ()
        if which == "missing_settings"
        else (
            (
                replace(settings, assinatura_composicao="b" * 64)
                if which == "stale_settings"
                else settings
            ),
        )
    )
    evaluation = evaluate_streamlit_voltage_drop(
        flow, None if which == "missing_plan" else plan, routes, parameters
    )
    first = next(
        x for x in evaluation.circuitos if x.identificacao_circuito == "CIR-ILU-01"
    )
    assert first.resultado is None and first.corrente is None
    assert first.estado == (
        CircuitVoltageDropState.REVISAR
        if which.startswith("stale")
        else CircuitVoltageDropState.PENDENTE
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("resistencia_ohm_km", D("3")),
        ("reatancia_ohm_km", D("2")),
        ("material", MaterialCondutor.ALUMINIO),
        ("secao", BitolaCondutorMM2(D("16"))),
        ("identificacao_cabo", "Outro cabo"),
        ("temperatura_condutor_c", D("80")),
        ("frequencia_hz", D("50")),
        ("disposicao", "Outra disposição"),
        ("fonte", "Outra fonte"),
        ("revisao_fonte", "2"),
        ("justificativa_reatancia_zero", "Justificativa registrada"),
    ],
)
def test_each_cable_input_changes_effective_engine_identity(
    field: str, value: Any
) -> None:
    flow, plan, route, settings = _context()
    original = evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
    updated = replace(
        settings, parametros=replace(settings.parametros, **{field: value})
    )
    changed = evaluate_streamlit_voltage_drop(flow, plan, (route,), (updated,))
    assert changed.motor.identidade != original.motor.identidade
    assert (
        next(
            x for x in changed.circuitos if x.identificacao_circuito == "CIR-ILU-01"
        ).resultado
        is not None
    )


def test_length_cos_limit_and_justification_recompute_with_new_identity() -> None:
    flow, plan, route, settings = _context()
    original = evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
    cases = [
        ((replace(route, comprimento_m=ComprimentoM(D("100"))),), settings),
        ((route,), replace(settings, cos_phi=D("0.8"))),
        ((route,), replace(settings, justificativa_modelo="Outra justificativa")),
        (
            (route,),
            replace(
                settings,
                limite=DeclaredVoltageDropLimit(
                    D("1"), "Fonte fictícia", "Trecho declarado"
                ),
            ),
        ),
    ]
    for lengths, item in cases:
        changed = evaluate_streamlit_voltage_drop(flow, plan, lengths, (item,))
        assert changed.motor.identidade != original.motor.identidade


def test_orphans_retained_and_duplicates_rejected() -> None:
    flow, plan, route, settings = _context()
    orphan = replace(settings, identificacao_circuito="CIR-TUE-999")
    evaluation = evaluate_streamlit_voltage_drop(
        flow, plan, (route,), (settings, orphan)
    )
    assert evaluation.parametros_orfaos == (orphan.identificacao_circuito,)
    assert (
        next(
            x for x in evaluation.circuitos if x.identificacao_circuito == "CIR-ILU-01"
        ).resultado
        is not None
    )
    with pytest.raises(ValueError, match="duplicadas"):
        evaluate_streamlit_voltage_drop(flow, plan, (route, route), (settings,))
    with pytest.raises(ValueError, match="duplicadas"):
        evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings, settings))


def _app() -> AppTest:
    app = generate_results(click_button(start_app(), "carregar exemplo residencial"))
    app = app.switch_page(PAGE + "circuits.py").run()
    app = set_selectbox(app, label_key("Ligação de CIR-ILU-01"), 3)
    app = click_button(app, "salvar plano de ligacoes")
    next(x for x in app.text_input if x.label == "Comprimento (m)").set_value("50")
    return click_button(app, "salvar comprimento")


def _fill(app: AppTest, *, confirm: bool = True, resistance: str = "2") -> AppTest:
    values = {
        "Resistência por condutor R (Ω/km)": resistance,
        "Reatância por condutor X (Ω/km)": "1",
        "Seção do cabo de referência (mm²)": "10",
        "Temperatura do condutor (°C)": "70",
        "Frequência dos parâmetros (Hz)": "60",
        "Identificação do cabo de referência": "Cabo fictício",
        "Disposição dos condutores": "Dois condutores iguais",
        "Fonte dos parâmetros R e X": "Fonte sintética",
        "Revisão da fonte dos parâmetros": "1",
        "Fator de deslocamento cos φ": "1",
        "Justificativa da hipótese para este circuito": "Hipótese fictícia revisada",
    }
    for widget in app.text_input:
        if widget.label in values:
            widget.set_value(values[widget.label])
    next(
        x for x in app.selectbox if x.label == "Material do cabo de referência"
    ).set_value(MaterialCondutor.COBRE)
    next(
        x for x in app.checkbox if x.label.startswith("Confirmo dois condutores")
    ).set_value(confirm)
    return click_button(app, "salvar parametros de queda")


def _rows(app: AppTest) -> list[dict[str, object]]:
    assert not app.exception
    return cast(
        list[dict[str, object]],
        next(
            x.value for x in app.dataframe if "Situação da queda" in x.value.columns
        ).to_dict(orient="records"),
    )


def test_real_form_no_defaults_confirmation_save_memory_remove_and_resave() -> None:
    app = _app()
    assert (
        next(x for x in app.text_input if x.label.startswith("Resistência por")).value
        == ""
    )
    assert (
        next(
            x for x in app.selectbox if x.label == "Material do cabo de referência"
        ).value
        is None
    )
    assert all(row["Queda estimada (V)"] == "—" for row in _rows(app))
    app = _fill(app, confirm=False)
    assert any("Confirme explicitamente" in x.value for x in app.error)
    app = _fill(app)
    assert (
        next(row for row in _rows(app) if row["Circuito"] == "CIR-ILU-01")[
            "Situação da queda"
        ]
        == "Calculado"
    )
    assert str(
        next(row for row in _rows(app) if row["Circuito"] == "CIR-ILU-01")[
            "Comparação do trecho"
        ]
    ).startswith("Sem comparação")
    assert any("Origem da corrente e tensão" in x.value for x in app.text)
    assert sum(x.language == "plaintext" for x in app.code) == 4
    (saved,) = app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
    app = click_button(app, "remover parametros de queda")
    assert all(row["Queda estimada (V)"] == "—" for row in _rows(app))
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == ()
    app = _fill(app)
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == (saved,)


@pytest.mark.parametrize("invalid", ["NaN", "Infinity", "0", "-2", "1e99", ""])
def test_invalid_form_never_changes_saved_inputs(invalid: str) -> None:
    app = _fill(_app())
    original = app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
    app = _fill(app, resistance=invalid)
    assert any("Parâmetros inválidos" in x.value for x in app.error)
    assert any("Use números finitos" in x.value for x in app.caption)
    assert not any(
        marker in x.value
        for x in app.text
        for marker in ("input_value", "input_type", "validation error")
    )
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == original
    assert (
        next(row for row in _rows(app) if row["Circuito"] == "CIR-ILU-01")[
            "Situação da queda"
        ]
        == "Calculado"
    )


def test_actual_page_hides_stale_result_and_requires_composition_review() -> None:
    app = _fill(_app())
    app = add_environment(app.switch_page(PAGE + "environments.py").run(), "Escritório")
    app = app.switch_page(PAGE + "circuits.py").run()
    assert not any("Situação da queda" in x.value.columns for x in app.dataframe)
    app = generate_results(app.switch_page(PAGE + "overview.py").run())
    app = app.switch_page(PAGE + "circuits.py").run()
    assert (
        next(row for row in _rows(app) if row["Circuito"] == "CIR-ILU-01")[
            "Queda estimada (V)"
        ]
        == "—"
    )
    assert (
        next(x for x in app.text_input if x.label.startswith("Resistência por")).value
        == ""
    )
    assert not next(
        x for x in app.checkbox if x.label.startswith("Confirmo dois condutores")
    ).value


def test_route_removal_and_imported_parameters_use_current_inputs_only() -> None:
    app = _fill(_app())
    saved = app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
    app = click_button(app, "remover comprimento")
    assert (
        next(row for row in _rows(app) if row["Circuito"] == "CIR-ILU-01")[
            "Queda estimada (V)"
        ]
        == "—"
    )
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == saved
    flow, plan, route, settings = _context()
    project = replace(
        build_residential_demo_input(),
        comprimentos_circuitos=(route,),
        parametros_queda_tensao=(settings,),
    )
    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(project)
    )
    evaluation = evaluate_streamlit_voltage_drop(
        flow, plan, imported.comprimentos_circuitos, imported.parametros_queda_tensao
    )
    assert (
        next(
            x for x in evaluation.circuitos if x.identificacao_circuito == "CIR-ILU-01"
        ).resultado
        is not None
    )


def test_adapter_rejects_unexpected_engine_failures_instead_of_zero_results() -> None:
    flow, plan, route, settings = _context()
    with (
        patch(
            "eletrocopilot.presentation.streamlit.voltage_drop_flow.avaliar_queda_tensao_circuitos",
            side_effect=RuntimeError("unexpected"),
        ),
        pytest.raises(RuntimeError, match="unexpected"),
    ):
        evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))


def test_phase_neutral_and_unsupported_connections_are_resolved_by_engine() -> None:
    flow = execute_streamlit_mvp_flow(
        replace(build_residential_demo_input(), tensao_padrao_v=D("127"))
    )
    settings = _settings(flow)
    route = StreamlitCircuitLengthInput(
        settings.identificacao_circuito,
        settings.assinatura_composicao,
        ComprimentoM(D("50")),
    )
    supply = flow.projeto.sistema_alimentacao
    assert supply is not None
    for phases, neutral, state in [
        ((FaseAlimentacao.FASE_1,), True, CircuitVoltageDropState.CALCULADO),
        (
            (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
            True,
            CircuitVoltageDropState.FORA_APLICABILIDADE,
        ),
    ]:
        plan = criar_plano_ligacoes_circuitos(
            divisao=flow.divisao_circuitos,
            sistema=supply,
            associacoes=(
                AssociacaoLigacaoCircuito(
                    settings.identificacao_circuito, LigacaoCircuito(phases, neutral)
                ),
            ),
        )
        evaluation = evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
        outcome = next(
            x
            for x in evaluation.circuitos
            if x.identificacao_circuito == settings.identificacao_circuito
        )
        assert outcome.estado == state
        if outcome.resultado is not None:
            assert outcome.resultado.entrada.tensao.valor == D("127")


@pytest.mark.parametrize(
    "limit,expected", [("99", "Dentro do limite"), ("0,0001", "Acima do limite")]
)
def test_real_form_optional_criterion_and_its_sources(
    limit: str, expected: str
) -> None:
    app = _fill(_app())
    next(
        x
        for x in app.checkbox
        if x.label == "Comparar com limite declarado para este trecho"
    ).set_value(True)
    for label, value in {
        "Limite declarado do trecho (%)": limit,
        "Referência do limite declarado": "Critério sintético",
        "Justificativa do limite para o trecho": "Apenas quadro até carga equivalente",
    }.items():
        next(x for x in app.text_input if x.label == label).set_value(value)
    app = click_button(app, "salvar parametros de queda")
    row = next(x for x in _rows(app) if x["Circuito"] == "CIR-ILU-01")
    assert str(row["Comparação do trecho"]).startswith(expected)
    assert any(
        "Referência do limite" in x.value.get("Parâmetro", []).values
        for x in app.dataframe
        if "Parâmetro" in x.value.columns
    )
    (settings,) = app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
    assert (
        settings.limite is not None
        and settings.limite.referencia == "Critério sintético"
    )


def test_zero_reactance_requires_justification_and_outside_estimate_remains_raw() -> (
    None
):
    app = _fill(_app())
    next(x for x in app.text_input if x.label.startswith("Reatância por")).set_value(
        "0"
    )
    app = click_button(app, "salvar parametros de queda")
    assert app.error
    assert any("X igual a zero exige justificativa" in x.value for x in app.caption)
    next(
        x for x in app.text_input if x.label.startswith("Justificativa para X")
    ).set_value("Parcela desprezada no exemplo sintético")
    app = click_button(app, "salvar parametros de queda")
    assert not app.error
    (settings,) = app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
    assert settings.parametros.reatancia_ohm_km == 0
    app = _fill(app, resistance="1e12")
    row = next(x for x in _rows(app) if x["Circuito"] == "CIR-ILU-01")
    assert row["Situação da queda"] == "Fora da aplicabilidade"
    assert D(str(row["Queda estimada (%)"]).replace(",", ".")) > 100


def test_switching_circuits_never_copies_drafts_and_orphans_need_explicit_removal() -> (
    None
):
    app = _fill(_app())
    saved = app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY][0]
    selector = next(
        x for x in app.selectbox if x.label == "Circuito para parâmetros de queda"
    )
    another = next(x for x in selector.options if x != saved.identificacao_circuito)
    app = selector.set_value(another).run()
    assert (
        next(x for x in app.text_input if x.label.startswith("Resistência por")).value
        == ""
    )
    assert not next(
        x for x in app.checkbox if x.label.startswith("Confirmo dois condutores")
    ).value
    orphan = replace(saved, identificacao_circuito="CIR-TUE-999")
    app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] = (saved, orphan)
    app = app.run()
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == (saved, orphan)
    app = click_button(app, "remover parametros de circuitos ausentes")
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == (saved,)
