"""AppTest coverage for the manual circuit connection interface."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    add_environment,
    circuit_connection_plan,
    click_button,
    generate_results,
    label_key,
    metric_value,
    result,
    selectbox_options,
    selectbox_value,
    set_checkbox,
    set_number_input,
    set_selectbox,
    start_app,
    text_contains,
)

from eletrocopilot.domain.enums import FaseAlimentacao


def _generated_demo() -> AppTest:
    app = start_app()
    app = click_button(app, "carregar exemplo residencial")
    return generate_results(app)


def _generated_demo_with_two_rooms() -> AppTest:
    app = _generated_demo()
    app = add_environment(
        app,
        "Cozinha",
        area_m2=9.0,
        perimeter_m=12.0,
    )
    return generate_results(app)


def _save_first_circuit_on_f2(app: AppTest) -> AppTest:
    first_circuit_id = result(app).divisao_circuitos.circuitos[0].identificacao
    app = set_selectbox(
        app,
        label_key(f"Ligação de {first_circuit_id}"),
        2,
    )
    return click_button(app, "salvar plano de ligacoes")


def test_connection_editor_starts_without_automatic_selection() -> None:
    app = _generated_demo()

    first_circuit_id = result(app).divisao_circuitos.circuitos[0].identificacao

    assert metric_value(app, "plano de ligacoes") == "Não definido"
    assert selectbox_value(app, label_key(f"Ligação de {first_circuit_id}")) == 0
    assert circuit_connection_plan(app) is None
    assert text_contains(app, "nenhuma fase é escolhida")
    assert app.exception == []


def test_biphasic_demo_exposes_only_manual_structural_options() -> None:
    app = _generated_demo()

    first_circuit_id = result(app).divisao_circuitos.circuitos[0].identificacao

    assert selectbox_options(
        app,
        label_key(f"Ligação de {first_circuit_id}"),
    ) == (
        "Não definida",
        "F1 + N",
        "F2 + N",
        "F1 + F2",
        "F1 + F2 + N",
    )
    assert app.exception == []


def test_manual_partial_plan_is_saved_in_session() -> None:
    app = _generated_demo()
    first_circuit_id = result(app).divisao_circuitos.circuitos[0].identificacao

    app = _save_first_circuit_on_f2(app)

    plan = circuit_connection_plan(app)

    assert plan is not None
    assert len(plan.associacoes) == 1
    assert plan.associacoes[0].identificacao_circuito == first_circuit_id
    assert plan.associacoes[0].ligacao.fases_utilizadas == (FaseAlimentacao.FASE_2,)
    assert metric_value(app, "plano de ligacoes") == "Atualizado"
    assert app.exception == []


def test_saved_manual_plan_can_be_removed() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert circuit_connection_plan(app) is not None

    app = click_button(app, "remover plano de ligacoes")

    assert circuit_connection_plan(app) is None
    assert metric_value(app, "plano de ligacoes") == "Não definido"
    assert app.exception == []


def test_voltage_only_change_preserves_manual_plan_as_current() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    saved_plan = circuit_connection_plan(app)
    assert saved_plan is not None

    app = set_number_input(
        app,
        "tensao fase-fase (v)",
        230.0,
    )
    app = click_button(app, "salvar")
    app = generate_results(app)

    assert circuit_connection_plan(app) == saved_plan
    assert metric_value(app, "plano de ligacoes") == "Atualizado"
    assert app.exception == []


def test_topology_change_marks_plan_stale_and_requires_explicit_discard() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert circuit_connection_plan(app) is not None

    app = set_checkbox(app, "f3", True)
    app = click_button(app, "salvar")
    app = generate_results(app)

    assert circuit_connection_plan(app) is not None
    assert metric_value(app, "plano de ligacoes") == "Desatualizado"
    assert text_contains(app, "não será reaproveitado silenciosamente")

    app = click_button(app, "descartar plano desatualizado")

    assert circuit_connection_plan(app) is None
    assert metric_value(app, "plano de ligacoes") == "Não definido"
    assert app.exception == []


def test_connection_editor_requires_declared_supply_system() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    assert metric_value(app, "plano de ligacoes") == "Não definido"
    assert text_contains(app, "declare o sistema de alimentacao")
    assert circuit_connection_plan(app) is None
    assert app.exception == []


def test_connection_editor_explains_separate_connection_current_flow() -> None:
    app = _generated_demo()

    assert text_contains(app, "corrente de referência do fluxo histórico")
    assert text_contains(app, "salve ao menos uma ligação manual")
    assert app.exception == []


def test_manual_phase_metrics_appear_after_saving_plan() -> None:
    app = _generated_demo()

    assert not text_contains(
        app,
        "balanceamento manual — leitura descritiva",
    )

    app = _save_first_circuit_on_f2(app)

    assert text_contains(
        app,
        "balanceamento manual — leitura descritiva",
    )
    assert metric_value(app, "corrente f1").startswith("0")
    assert not metric_value(app, "corrente f2").startswith("0")
    assert metric_value(app, "corrente minima")
    assert metric_value(app, "corrente maxima")
    assert metric_value(app, "amplitude entre fases")
    assert text_contains(app, "fases com maior corrente: f2")
    assert text_contains(app, "circuitos ainda sem ligacao")
    assert app.exception == []


def test_manual_phase_change_updates_descriptive_extremes() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert text_contains(app, "fases com maior corrente: f2")
    assert text_contains(app, "fases com menor corrente: f1")

    first_circuit_id = result(app).divisao_circuitos.circuitos[0].identificacao
    app = set_selectbox(
        app,
        label_key(f"Ligação de {first_circuit_id}"),
        1,
    )
    app = click_button(app, "salvar plano de ligacoes")

    assert text_contains(app, "fases com maior corrente: f1")
    assert text_contains(app, "fases com menor corrente: f2")
    assert app.exception == []


def test_manual_metrics_distinguish_description_from_suggestion() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert text_contains(app, "a tela nao recomenda fase")
    assert text_contains(app, "esta secao descreve o plano atual")
    assert text_contains(app, "aplicar a sugestao exige confirmacao")
    assert not text_contains(app, "fase recomendada")
    assert app.exception == []


def test_removing_plan_removes_manual_phase_metrics() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert text_contains(
        app,
        "balanceamento manual — leitura descritiva",
    )
    assert circuit_connection_plan(app) is not None

    app = click_button(app, "remover plano de ligacoes")

    assert circuit_connection_plan(app) is None
    assert metric_value(app, "plano de ligacoes") == "Não definido"
    assert not text_contains(
        app,
        "balanceamento manual — leitura descritiva",
    )
    assert app.exception == []


def test_stale_plan_does_not_expose_manual_phase_metrics_as_current() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert text_contains(
        app,
        "balanceamento manual — leitura descritiva",
    )

    app = set_checkbox(app, "f3", True)
    app = click_button(app, "salvar")
    app = generate_results(app)

    assert circuit_connection_plan(app) is not None
    assert metric_value(app, "plano de ligacoes") == "Desatualizado"
    assert text_contains(
        app,
        "não será reaproveitado silenciosamente",
    )
    assert not text_contains(
        app,
        "balanceamento manual — leitura descritiva",
    )
    assert app.exception == []


def test_mixed_manual_plan_keeps_loaded_phases_and_pending_circuits() -> None:
    app = _generated_demo()

    circuits = result(app).divisao_circuitos.circuitos
    first_id = circuits[0].identificacao
    second_id = circuits[1].identificacao

    app = set_selectbox(
        app,
        label_key(f"Ligação de {first_id}"),
        1,
    )
    app = set_selectbox(
        app,
        label_key(f"Ligação de {second_id}"),
        2,
    )
    app = click_button(app, "salvar plano de ligacoes")

    plan = circuit_connection_plan(app)

    assert plan is not None
    assert len(plan.associacoes) == 2
    assert plan.associacoes[0].identificacao_circuito == first_id
    assert plan.associacoes[0].ligacao.fases_utilizadas == (FaseAlimentacao.FASE_1,)
    assert plan.associacoes[1].identificacao_circuito == second_id
    assert plan.associacoes[1].ligacao.fases_utilizadas == (FaseAlimentacao.FASE_2,)

    assert not metric_value(app, "corrente f1").startswith("0")
    assert not metric_value(app, "corrente f2").startswith("0")
    assert text_contains(app, "diferenças absolutas entre fases")
    assert text_contains(app, "circuitos ainda sem ligacao")
    assert app.exception == []


def test_phase_suggestion_without_improvement_has_no_apply_action() -> None:
    app = _generated_demo()
    app = _save_first_circuit_on_f2(app)

    assert not text_contains(app, "aplicar sugestao")
    assert app.exception == []
